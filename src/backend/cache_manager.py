"""
Caches LLM responses to avoid reprocessing
"""

import json
import hashlib
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class CacheManager:
    """Simple file-based cache for LLM responses"""
    
    def __init__(self, cache_dir: Path = Path(".cache")):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(exist_ok=True)
        logger.info(f"Cache initialized at {cache_dir}")
    
    def _get_cache_path(self, key: str) -> Path:
        """Generate cache file path from key"""
        # Use hash to avoid filesystem issues
        key_hash = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{key_hash}.json"
    
    def get(self, key: str) -> Optional[str]:
        """Retrieve cached value"""
        cache_path = self._get_cache_path(key)
        
        if cache_path.exists():
            try:
                with open(cache_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    logger.debug(f"Cache hit for {key[:50]}...")
                    return data.get('value')
            except Exception as e:
                logger.warning(f"Cache read error: {e}")
        
        logger.debug(f"Cache miss for {key[:50]}...")
        return None
    
    def set(self, key: str, value: str):
        """Store value in cache"""
        cache_path = self._get_cache_path(key)
        
        try:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump({'key': key, 'value': value}, f)
            logger.debug(f"Cached response for {key[:50]}...")
        except Exception as e:
            logger.warning(f"Cache write error: {e}")
    
    def clear(self):
        """Clear all cached data"""
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink()
        logger.info("Cache cleared")
