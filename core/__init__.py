"""
Core Components
===============

Core components for the multi-tool agent system.

Modules:
--------
- tool_base: Abstract base class for all tools
- config: Configuration management system
- cache: Caching system with TTL support

Classes:
--------
- Tool: Abstract base class that all tools must inherit from
- Config: Configuration manager for API keys and settings
- Cache: In-memory cache with time-based expiration

Functions:
----------
- get_config(): Get the global configuration instance
- set_config(config): Set the global configuration instance
- get_cache(): Get the global cache instance

Example:
--------
>>> from core import Tool, get_config
>>> 
>>> # Access configuration
>>> config = get_config()
>>> api_key = config.get('weather.api_key')
>>> 
>>> # Create a custom tool
>>> class MyTool(Tool):
...     def execute(self, query, **kwargs):
...         return {'success': True, 'result': 'done'}
...     def get_description(self):
...         return "My custom tool"
...     def get_parameters(self):
...         return {'query': 'Input query'}
...     def get_keywords(self):
...         return ['custom', 'my']
"""

from .tool_base import Tool
from .config import Config, get_config, set_config
from .cache import Cache, get_cache

__all__ = [
    'Tool',
    'Config',
    'get_config',
    'set_config',
    'Cache',
    'get_cache',
]

# Version info
__version__ = "1.0.0"