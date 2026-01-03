"""
Configuration and settings management
"""

import json
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manages application configuration"""
    
    def __init__(self, config_file: Path = None):
        if config_file is None:
            # Use user's home directory
            config_dir = Path.home() / '.notetex'
            config_dir.mkdir(exist_ok=True)
            config_file = config_dir / 'config.json'
        
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> dict:
        """Load configuration from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                logger.info(f"Config loaded from {self.config_file}")
                return config
            except Exception as e:
                logger.warning(f"Failed to load config: {e}")
        
        # Default config
        return {
            'api_key': '',
            'last_output_dir': str(Path('output')),
            'default_formats': ['tex'],
            'skip_refinement': False,
            'use_cache': True
        }
    
    def _save_config(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            logger.debug("Config saved")
        except Exception as e:
            logger.error(f"Failed to save config: {e}")
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key: str, value):
        """Set configuration value"""
        self.config[key] = value
        self._save_config()
    
    def get_api_key(self) -> Optional[str]:
        """Get saved API key"""
        return self.config.get('api_key')
    
    def set_api_key(self, api_key: str):
        """Save API key"""
        self.set('api_key', api_key)
        logger.info("API key saved")
