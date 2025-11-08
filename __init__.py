"""
Multi-Tool Agent System
=======================

A sophisticated, production-ready agent system that intelligently routes 
queries to appropriate tools with automatic retry, fallback, and tool 
chaining capabilities.

Features:
---------
- Intelligent tool selection based on query keywords
- Tool chaining for complex multi-step operations
- Automatic retry logic with configurable attempts
- Fallback strategies when primary tools fail
- Caching system to reduce API calls
- Configuration management for API keys
- Execution planning and tracking
- Conversation history

Available Tools:
----------------
- Calculator: Mathematical computations
- WebSearch: Internet search via SERP API
- Weather: Current weather data via OpenWeatherMap
- ImageAnalyzer: Image analysis and object detection

Quick Start:
-----------
>>> from agent import AdvancedAgent, ToolRegistry
>>> from tools import Calculator, Weather, WebSearch
>>> 
>>> registry = ToolRegistry()
>>> registry.register_tool(Calculator())
>>> registry.register_tool(Weather())
>>> registry.register_tool(WebSearch())
>>> 
>>> agent = AdvancedAgent(registry)
>>> response = agent.run("Calculate 25 * 4")
>>> print(response.result)  # 100

Version: 1.0.0
Author: Multi-Tool Agent Team
License: MIT
"""

__version__ = "1.0.0"
__author__ = "Multi-Tool Agent Team"
__license__ = "MIT"

# Import main components for easy access
from .agent import (
    ToolRegistry,
    Agent,
    AgentResponse,
    AdvancedAgent,
    ExecutionPlan,
    ExecutionStep,
    StepStatus
)

from .tools import (
    Calculator,
    WebSearch,
    Weather,
    ImageAnalyzer
)

from .core import (
    Tool,
    Config,
    get_config,
    set_config,
    Cache,
    get_cache
)

__all__ = [
    # Agent components
    'ToolRegistry',
    'Agent',
    'AgentResponse',
    'AdvancedAgent',
    'ExecutionPlan',
    'ExecutionStep',
    'StepStatus',
    
    # Tools
    'Calculator',
    'WebSearch',
    'Weather',
    'ImageAnalyzer',
    
    # Core
    'Tool',
    'Config',
    'get_config',
    'set_config',
    'Cache',
    'get_cache',
]