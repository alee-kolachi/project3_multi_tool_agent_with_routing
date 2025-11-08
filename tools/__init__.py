"""
Tools Collection
================

Collection of tools for the multi-tool agent system.

Available Tools:
----------------

Calculator
----------
Performs mathematical computations with safe expression evaluation.
Keywords: calculate, compute, math, add, subtract, multiply, divide

WebSearch
---------
Searches the internet using SERP API (with mock fallback).
Keywords: search, find, look up, google, web, what is, how to

Weather
-------
Gets current weather conditions using OpenWeatherMap API.
Keywords: weather, temperature, forecast, climate, conditions

ImageAnalyzer
-------------
Analyzes images for objects, text, colors, and scene classification.
Keywords: image, photo, picture, analyze, describe, identify

Example Usage:
--------------
>>> from tools import Calculator, Weather
>>> 
>>> # Use Calculator
>>> calc = Calculator()
>>> result = calc.execute("2 + 2")
>>> print(result['result'])  # 4
>>> 
>>> # Use Weather
>>> weather = Weather()
>>> result = weather.execute("London")
>>> print(result['result']['temperature'])  # 15.5

Adding Custom Tools:
--------------------
To add a new tool:
1. Create a new file in this directory
2. Inherit from ..core.Tool
3. Implement required methods: execute, get_description, get_parameters, get_keywords
4. Import and add to __all__ below
"""

from .calculator import Calculator
from .web_search import WebSearch
from .weather import Weather
from .image_analyzer import ImageAnalyzer

__all__ = [
    'Calculator',
    'WebSearch',
    'Weather',
    'ImageAnalyzer',
]

# Tool metadata
TOOL_DESCRIPTIONS = {
    'Calculator': 'Mathematical computations',
    'WebSearch': 'Internet search via SERP API',
    'Weather': 'Current weather data via OpenWeatherMap',
    'ImageAnalyzer': 'Image analysis and object detection',
}

def get_available_tools():
    """
    Get a list of all available tool classes.
    
    Returns:
        list: List of tool class objects
    """
    return [Calculator, WebSearch, Weather, ImageAnalyzer]


def get_tool_descriptions():
    """
    Get descriptions of all available tools.
    
    Returns:
        dict: Dictionary mapping tool names to descriptions
    """
    return TOOL_DESCRIPTIONS.copy()


def create_all_tools():
    """
    Create instances of all available tools.
    
    Returns:
        list: List of instantiated tool objects
    """
    return [tool_class() for tool_class in get_available_tools()]


# Version info
__version__ = "1.0.0"