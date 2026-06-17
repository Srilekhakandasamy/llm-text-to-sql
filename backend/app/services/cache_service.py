"""
In-memory cache for query translation and execution results
"""
import time
import logging
from typing import Optional, Tuple, Dict, Any

logger = logging.getLogger(__name__)


class QueryCache:
    """In-memory cache singleton for TextToSQL queries"""
    
    _instance = None
    _cache: Dict[str, Dict[str, Any]] = {}
    _ttl_seconds = 300  # 5 minutes TTL

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(QueryCache, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    def _get_key(self, database_id: str, question: str) -> str:
        # Normalize question to lower case and strip whitespace
        normalized_q = " ".join(question.strip().lower().split())
        return f"{database_id}:{normalized_q}"

    def get(self, database_id: str, question: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached query info if present and not expired"""
        key = self._get_key(database_id, question)
        if key in self._cache:
            entry = self._cache[key]
            if time.time() - entry["timestamp"] < self._ttl_seconds:
                logger.info(f"Cache hit for key: {key}")
                return entry["data"]
            else:
                logger.info(f"Cache expired for key: {key}")
                del self._cache[key]
        return None

    def set(self, database_id: str, question: str, data: Dict[str, Any]) -> None:
        """Store query info in cache with current timestamp"""
        key = self._get_key(database_id, question)
        logger.info(f"Caching result for key: {key}")
        self._cache[key] = {
            "timestamp": time.time(),
            "data": data
        }

    def clear(self) -> None:
        """Clear cache contents"""
        self._cache.clear()
        logger.info("Query cache cleared")


def get_cache() -> QueryCache:
    """Get global cache instance"""
    return QueryCache()
