"""
core/config.py
Configuration management for API keys and settings.
"""

import os
from typing import Dict, Any, Optional
import json


class Config:
    """
    Configuration manager for API keys and settings.
    
    Supports:
    - Environment variables
    - Config file (config.json)
    - In-memory settings
    """
    
    def __init__(self, config_file: str = "config.json"):
        """
        Initialize configuration.
        
        Args:
            config_file: Path to JSON configuration file
        """
        self.config_file = config_file
        self._settings: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from file and environment."""
        # Try to load from file
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    self._settings = json.load(f)
            except Exception as e:
                print(f"⚠️  Warning: Could not load config file: {e}")
        
        # Environment variables override file settings
        self._load_from_env()
    
    def _load_from_env(self) -> None:
        """Load settings from environment variables."""
        env_mappings = {
            'OPENWEATHER_API_KEY': 'weather.api_key',
            'WEATHER_API_KEY': 'weather.api_key',
            'SERP_API_KEY': 'search.api_key',
            'SERPAPI_KEY': 'search.api_key',
            'USE_MOCK_APIS': 'general.use_mock',
        }
        
        for env_var, config_key in env_mappings.items():
            value = os.getenv(env_var)
            if value:
                self.set(config_key, value)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.
        
        Supports nested keys with dot notation: 'weather.api_key'
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self._settings
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value.
        
        Supports nested keys with dot notation: 'weather.api_key'
        
        Args:
            key: Configuration key
            value: Value to set
        """
        keys = key.split('.')
        current = self._settings
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
    
    def save(self) -> bool:
        """
        Save configuration to file.
        
        Returns:
            True if saved successfully
        """
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self._settings, f, indent=2)
            return True
        except Exception as e:
            print(f"⚠️  Warning: Could not save config: {e}")
            return False
    
    def has(self, key: str) -> bool:
        """Check if a configuration key exists."""
        return self.get(key) is not None
    
    def get_all(self) -> Dict[str, Any]:
        """Get all configuration settings."""
        return self._settings.copy()
    
    def __repr__(self) -> str:
        # Mask sensitive values
        safe_settings = {}
        for key, value in self._settings.items():
            if isinstance(value, dict):
                safe_settings[key] = {
                    k: '***' if 'key' in k.lower() or 'secret' in k.lower() else v
                    for k, v in value.items()
                }
            else:
                safe_settings[key] = '***' if 'key' in key.lower() else value
        
        return f"Config({safe_settings})"


# Global config instance
_global_config: Optional[Config] = None


def get_config() -> Config:
    """Get the global configuration instance."""
    global _global_config
    if _global_config is None:
        _global_config = Config()
    return _global_config


def set_config(config: Config) -> None:
    """Set the global configuration instance."""
    global _global_config
    _global_config = config