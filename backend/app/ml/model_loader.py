"""
Model loading and multi-engine SQL generation interface.
Allows running locally with PyTorch/LoRA, using Gemini API, or using a fast mock fallback.
"""
import logging
import re
import requests
from typing import Optional

from app.config import settings

logger = logging.getLogger(__name__)


class ModelLoader:
    """Load and manage LLM models with multi-engine execution support"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = None
        self.engine = settings.LLM_ENGINE.lower()
        self.fallback_active = False
        
        logger.info(f"Configured inference engine: {self.engine}")
        
        if self.engine == "local":
            self._load_local_model()
        else:
            logger.info("Using cloud or mock engine; skipping heavy local model load.")

    def _load_local_model(self):
        """Lazy load local torch/peft models to keep RAM low if mock/gemini is used"""
        try:
            import torch
            from transformers import AutoTokenizer, AutoModelForCausalLM
            from peft import get_peft_model, PeftConfig
        except ModuleNotFoundError as e:
            logger.warning(
                f"ML libraries missing ({e}). Falling back to mock/gemini modes."
            )
            self.fallback_active = True
            return

        try:
            logger.info(f"Loading local base model: {settings.MODEL_NAME}")
            self.device = settings.MODEL_DEVICE
            if self.device == "auto":
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
            
            self.tokenizer = AutoTokenizer.from_pretrained(settings.MODEL_NAME)
            
            if settings.QUANTIZATION_BITS == 4:
                from transformers import BitsAndBytesConfig
                quant_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4"
                )
                self.model = AutoModelForCausalLM.from_pretrained(
                    settings.MODEL_NAME,
                    quantization_config=quant_config,
                    device_map="auto"
                )
            else:
                self.model = AutoModelForCausalLM.from_pretrained(
                    settings.MODEL_NAME,
                    torch_dtype=torch.float16,
                    device_map="auto"
                )
            
            if settings.LORA_ADAPTER_PATH:
                logger.info(f"Loading local LoRA adapter: {settings.LORA_ADAPTER_PATH}")
                self.model = get_peft_model(
                    self.model, 
                    PeftConfig.from_pretrained(settings.LORA_ADAPTER_PATH)
                )
            
            logger.info("Local ML model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load local model: {e}. Activating fallback.")
            self.fallback_active = True

    def generate(
        self,
        prompt: str,
        max_tokens: int = None,
        temperature: float = None,
        top_p: float = None
    ) -> str:
        """Generate SQL from prompt using the configured engine"""
        # Read API key if dynamically passed in settings
        api_key = settings.GEMINI_API_KEY
        
        # Determine active engine
        active_engine = self.engine
        if active_engine == "local" and self.fallback_active:
            if api_key:
                active_engine = "gemini"
            else:
                active_engine = "mock"
        
        logger.info(f"Generating SQL using engine: {active_engine}")
        
        if active_engine == "gemini" and api_key:
            return self._generate_gemini(prompt, api_key, max_tokens, temperature)
        elif active_engine == "gemini":
            logger.warning("Gemini engine requested but GEMINI_API_KEY is empty. Using mock instead.")
            return self._generate_mock(prompt)
        elif active_engine == "local" and self.model and self.tokenizer:
            return self._generate_local(prompt, max_tokens, temperature, top_p)
        else:
            return self._generate_mock(prompt)

    def _generate_local(self, prompt: str, max_tokens: int, temperature: float, top_p: float) -> str:
        import torch
        max_tokens = max_tokens or settings.MAX_TOKENS
        temperature = temperature or settings.TEMPERATURE
        top_p = top_p or settings.TOP_P
        
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=True
            )
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return generated_text.replace(prompt, "").strip()

    def _generate_gemini(self, prompt: str, api_key: str, max_tokens: int, temperature: float) -> str:
        try:
            # Clean prompt to keep payload smaller
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            headers = {"Content-Type": "application/json"}
            
            # System instruction embedded in system prompt
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": temperature or 0.1,
                    "maxOutputTokens": max_tokens or 256
                }
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=15)
            if response.status_code == 200:
                res_data = response.json()
                text = res_data["candidates"][0]["content"]["parts"][0]["text"].strip()
                
                # Strip markdown code blocks if present
                if "```sql" in text:
                    text = text.split("```sql")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()
                
                logger.info(f"Gemini API SQL generated: {text}")
                return text
            else:
                logger.error(f"Gemini API returned status {response.status_code}: {response.text}")
                return self._generate_mock(prompt)
        except Exception as e:
            logger.error(f"Gemini API connection error: {e}")
            return self._generate_mock(prompt)

    def _generate_mock(self, prompt: str) -> str:
        """Rule-based SQL mapper that matches standard questions or creates basic heuristics"""
        # Extract the natural language question from prompt block
        question_match = re.search(r"### Question\n(.*?)\n", prompt, re.DOTALL)
        question = question_match.group(1).strip() if question_match else prompt
        
        q_lower = question.lower()
        
        # Check database context from prompt
        db_context = "customers_db"
        if "product" in q_lower or "price" in q_lower:
            db_context = "ecommerce_db"
            
        logger.info(f"Mock SQL generation for question: '{question}' (DB: {db_context})")
        
        # 1. Customers DB Mock Queries
        if db_context == "customers_db":
            if "top" in q_lower and "spending" in q_lower:
                if "3" in q_lower:
                    return "SELECT c.id, c.name, SUM(o.amount) AS total_spending FROM customers c JOIN orders o ON c.id = o.customer_id GROUP BY c.id, c.name ORDER BY total_spending DESC LIMIT 3;"
                return "SELECT c.id, c.name, SUM(o.amount) AS total_spending FROM customers c JOIN orders o ON c.id = o.customer_id GROUP BY c.id, c.name ORDER BY total_spending DESC LIMIT 10;"
            elif "spending" in q_lower:
                return "SELECT c.id, c.name, SUM(o.amount) AS total_spending FROM customers c JOIN orders o ON c.id = o.customer_id GROUP BY c.id, c.name ORDER BY total_spending DESC;"
            elif "boston" in q_lower:
                return "SELECT * FROM customers WHERE city = 'Boston';"
            elif "new york" in q_lower:
                return "SELECT * FROM customers WHERE city = 'New York';"
            elif "may 2026" in q_lower or "may" in q_lower:
                return "SELECT * FROM orders WHERE order_date >= '2026-05-01' AND order_date <= '2026-05-31';"
            elif "orders" in q_lower:
                return "SELECT * FROM orders;"
            else:
                return "SELECT * FROM customers;"
                
        # 2. Ecommerce DB Mock Queries
        else:
            if "cheaper" in q_lower or "under" in q_lower or "less" in q_lower:
                price = "100"
                price_match = re.search(r"\d+", q_lower)
                if price_match:
                    price = price_match.group(0)
                return f"SELECT * FROM products WHERE price < {price};"
            elif "quantity" in q_lower or "sold" in q_lower or "popular" in q_lower:
                return "SELECT p.id, p.name, SUM(po.quantity) AS total_sold FROM products p JOIN product_orders po ON p.id = po.product_id GROUP BY p.id, p.name ORDER BY total_sold DESC;"
            elif "may 5" in q_lower or "2026-05-05" in q_lower:
                return "SELECT po.id, p.name, po.quantity, po.order_date FROM product_orders po JOIN products p ON po.product_id = p.id WHERE po.order_date = '2026-05-05';"
            else:
                return "SELECT * FROM products;"


# Global model instance
_model_instance: Optional[ModelLoader] = None


def get_model() -> ModelLoader:
    """Get or create model instance (singleton)"""
    global _model_instance
    if _model_instance is None:
        _model_instance = ModelLoader()
    return _model_instance
