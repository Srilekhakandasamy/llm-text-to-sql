"""
Configuration management using Pydantic Settings
"""
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "TextToSQL"
    APP_ENV: str = "development"
    DEBUG: bool = True
    
    # API
    API_V1_STR: str = "/api/v1"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    
    # Database
    # Keep defaults; you can override with root .env.
    DATABASE_URL: str = "postgresql://postgres:dev_password@localhost:5432/texttosql"


    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # ML Model
    MODEL_NAME: str = "codellama/CodeLlama-7b-Instruct-hf"
    LORA_ADAPTER_PATH: str = "./ml-training/checkpoints/codellama-7b-lora-v1"
    MODEL_DEVICE: str = "auto"
    QUANTIZATION_BITS: int = 4
    
    # Fallback and Multi-Engine config
    LLM_ENGINE: str = "mock"  # local, gemini, mock
    GEMINI_API_KEY: str = ""
    
    # Inference
    MAX_TOKENS: int = 512
    TEMPERATURE: float = 0.1
    TOP_P: float = 0.95
    MAX_QUERY_TIMEOUT: int = 30
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    # Monitoring
    PROMETHEUS_ENABLED: bool = True
    PROMETHEUS_PORT: int = 9090
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
