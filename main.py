"""
main.py
Demo script for Step 5: Real API Integrations (Weather & Image Analyzer)
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from .tools.calculator import Calculator
from .tools.web_search import WebSearch
from .tools.weather import Weather
from .tools.image_analyzer import ImageAnalyzer
from .agent.tool_registry import ToolRegistry
from .agent.advanced_agent import AdvancedAgent
from .core.config import get_config
from .core.cache import get_cache


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_response(response):
    """Pretty print an agent response."""
    if response.success:
        print(f"\n✅ SUCCESS")
        print(f"   Result: {response.result}")
        if hasattr(response, 'tool_used'):
            print(f"   Tool: {response.tool_used}")
    else:
        print(f"\n❌ FAILED")
        print(f"   Error: {response.error}")


def demo_config_system():
    """Demonstrate configuration management."""
    
    print_section("STEP 5: Configuration Management")
    
    config = get_config()
    
    print("\n⚙️  Configuration System:")
    print(f"   {config}")
    
    # Set some config values
    print("\n🔧 Setting configuration values:")
    config.set('weather.api_key', 'demo_key_12345')
    config.set('general.use_mock', True)
    config.set('cache.ttl', 600)
    
    print("   ✓ weather.api_key = '***'")
    print("   ✓ general.use_mock = True")
    print("   ✓ cache.ttl = 600")
    
    # Retrieve values
    print("\n📖 Reading configuration:")
    print(f"   use_mock: {config.get('general.use_mock')}")
    print(f"   cache ttl: {config.get('cache.ttl')}")
    print(f"   has api key: {config.has('weather.api_key')}")


def demo_cache_system():
    """Demonstrate caching system."""
    
    print_section("Caching System")
    
    cache = get_cache()
    
    print("\n💾 Cache System Demo:")
    print(f"   Initial state: {cache}")
    
    # Add some items
    print("\n📥 Adding items to cache:")
    cache.set('user:123', {'name': 'Alice', 'age': 30}, ttl=10)
    cache.set('weather:london', {'temp': 15.5}, ttl=300)
    cache.set('calc:2+2', 4, ttl=60)
    
    print(f"   ✓ Added 3 items")
    print(f"   Cache state: {cache}")
    
    # Retrieve items
    print("\n📤 Retrieving from cache:")
    result = cache.get('user:123')
    print(f"   user:123 = {result} (HIT)")
    
    result = cache.get('nonexistent')
    print(f"   nonexistent = {result} (MISS)")
    
    # Show stats
    print("\n📊 Cache Statistics:")
    stats = cache.get_stats()
    for key, value in stats.items():
        print(f"   • {key}: {value}")


def demo_weather_tool():
    """Demonstrate weather tool."""
    
    print_section("Weather Tool - API Integration")
    
    registry = ToolRegistry()
    weather = Weather()  # Force mock mode for demo
    registry.register_tool(weather)
    
    agent = AdvancedAgent(registry)
    
    print("\n🌤️  Weather Queries:")
    
    cities = ['London', 'New York', 'Tokyo']
    
    for city in cities:
        print(f"\n{'─'*60}")
        print(f"📍 Query: Weather in {city}")
        response = agent.run(f"weather in {city}")
        
        if response.success:
            weather_data = response.result
            print(weather_data)


def demo_weather_caching():
    """Demonstrate weather caching."""
    
    print_section("Weather Caching")
    
    registry = ToolRegistry()
    weather = Weather()
    registry.register_tool(weather)
    
    agent = AdvancedAgent(registry)
    cache = get_cache()
    cache.clear()  # Start fresh
    
    print("\n🔄 Testing cache behavior:")
    
    # First request
    print("\n1️⃣  First request (cache miss):")
    response = agent.run("weather in Paris")
    print(f"   Cached: {response.result.get('cached', False)}")
    print(f"   Temp: {response.result['temperature']}°C")
    
    # Second request (should be cached)
    print("\n2️⃣  Second request (cache hit):")
    response = agent.run("weather in Paris")
    print(f"   Cached: {response.result.get('cached', False)}")
    print(f"   Temp: {response.result['temperature']}°C")
    
    # Show cache stats
    print("\n📊 Cache statistics:")
    stats = cache.get_stats()
    print(f"   Hit rate: {stats['hit_rate']}")
    print(f"   Total requests: {stats['total_requests']}")


def demo_image_analyzer():
    """Demonstrate image analyzer tool."""
    
    print_section("Image Analyzer Tool")
    
    registry = ToolRegistry()
    registry.register_tool(ImageAnalyzer())
    
    agent = AdvancedAgent(registry)
    
    print("\n🖼️  Image Analysis Demos:")
    
    images = ['cat.jpg', 'city.jpg', 'document.jpg']
    
    for image in images:
        print(f"\n{'─'*60}")
        print(f"📸 Analyzing: {image}")
        response = agent.run(f"analyze image {image}")
        
        if response.success:
            analysis = response.result
            
            print(f"   Scene: {analysis.get('scene', 'N/A')}")
            print(f"   Confidence: {analysis.get('confidence', 'N/A')}")
            
            if 'objects' in analysis:
                print(f"   Objects detected:")
                for obj in analysis['objects'][:3]:
                    print(f"      • {obj['label']} ({obj['confidence']:.0%})")
            
            if 'text' in analysis and analysis['text']:
                print(f"   Text detected:")
                for text_item in analysis['text']:
                    print(f"      • \"{text_item['text']}\"")
            
            if 'summary' in analysis:
                print(f"   Summary: {analysis['summary']}")


def demo_image_analysis_types():
    """Demonstrate different types of image analysis."""
    
    print_section("Image Analysis Types")
    
    registry = ToolRegistry()
    registry.register_tool(ImageAnalyzer())
    
    agent = AdvancedAgent(registry)
    
    image = 'city.jpg'
    analysis_types = ['objects', 'colors', 'text']
    
    print(f"\n🔬 Analyzing '{image}' with different analysis types:\n")
    
    for analysis_type in analysis_types:
        print(f"{'─'*60}")
        print(f"📊 Analysis type: {analysis_type}")
        
        response = agent.run(
            f"analyze image {image}",
            analysis_type=analysis_type
        )
        
        if response.success:
            analysis = response.result
            
            if 'objects' in analysis:
                print(f"   Objects: {[o['label'] for o in analysis['objects']]}")
            
            if 'colors' in analysis:
                colors = [f"{c['color']} ({c['percentage']}%)" for c in analysis['colors']]
                print(f"   Colors: {colors}")
            
            if 'text' in analysis:
                if analysis['text']:
                    texts = [t['text'] for t in analysis['text']]
                    print(f"   Text: {texts}")
                else:
                    print(f"   Text: None detected")
        
        print()


def demo_multi_tool_workflow():
    """Demonstrate using multiple tools together."""
    
    print_section("Multi-Tool Workflow")
    
    registry = ToolRegistry()
    registry.register_tool(Calculator())
    registry.register_tool(Weather(use_mock=True))
    registry.register_tool(ImageAnalyzer())
    
    agent = AdvancedAgent(registry)
    agent.set_verbose(True)
    
    print("\n🎭 Complex workflow with multiple tools:\n")
    
    # Chain weather and calculation
    print("Scenario: Check weather and calculate temperature difference")
    response = agent.run_with_plan(
        "weather in London and calculate 15 + 10"
    )


def demo_all_tools_together():
    """Demonstrate all tools working together."""
    
    print_section("Complete System Demo - All Tools")
    
    # Setup all tools
    registry = ToolRegistry()
    registry.register_tool(Calculator())
    registry.register_tool(WebSearch())
    registry.register_tool(Weather(use_mock=True))
    registry.register_tool(ImageAnalyzer())
    
    agent = AdvancedAgent(registry)
    
    print(f"\n🎯 Agent ready with {len(registry)} tools:")
    for tool_name in registry.list_tools():
        print(f"   • {tool_name}")
    
    print("\n🎪 Demo queries:\n")
    
    queries = [
        ("Calculate 25 * 4", "Calculator"),
        ("What's the weather in Tokyo?", "Weather"),
        ("Analyze image cat.jpg", "ImageAnalyzer"),
        ("Search for Python tutorials", "WebSearch"),
    ]
    
    for query, expected_tool in queries:
        print(f"{'─'*60}")
        print(f"💬 User: {query}")
        
        response = agent.run(query)
        
        if response.success:
            print(f"🤖 Agent: ✓ Success")
            
            # Format response based on tool
            if expected_tool == "Weather":
                result = response.result
                print(f"   {result['location']}: {result['temperature']}°C, {result['description']}")
            elif expected_tool == "ImageAnalyzer":
                result = response.result
                print(f"   {result.get('summary', 'Analysis complete')}")
            else:
                print(f"   Result: {response.result}")
        else:
            print(f"🤖 Agent: ✗ {response.error}")
        
        print()


def main():
    """Main demo function."""
    
    print("\n" + "🌟" * 35)
    print("  MULTI-TOOL AGENT SYSTEM - STEP 5")
    print("  Real API Integrations Demo")
    print("🌟" * 35)
    
    # 1. Configuration system
    demo_config_system()
    
    # 2. Caching system
    demo_cache_system()
    
    # 3. Weather tool
    demo_weather_tool()
    
    # 4. Weather caching
    demo_weather_caching()
    
    # 5. Image analyzer
    demo_image_analyzer()
    
    # 6. Different analysis types
    demo_image_analysis_types()
    
    # 7. Multi-tool workflow
    demo_multi_tool_workflow()
    
    # 8. All tools together
    demo_all_tools_together()
    
    # Final summary
    print_section("Step 5 Complete! 🎊")
    print("\n✅ What we built:")
    print("   • Configuration management (API keys, settings)")
    print("   • Caching system (reduce API calls, improve performance)")
    print("   • Weather tool (real API with mock fallback)")
    print("   • Image analyzer (simulated computer vision)")
    print("   • Cache statistics and monitoring")
    
    print("\n🔧 New Tools:")
    print("   • Weather - Get current weather for any city")
    print("   • ImageAnalyzer - Analyze images (objects, text, colors)")
    
    print("\n📈 Complete Progress:")
    print("   Step 1: ✓ Tool base class & Calculator")
    print("   Step 2: ✓ Tool registry & Web search")
    print("   Step 3: ✓ Agent orchestrator")
    print("   Step 4: ✓ Chaining, retry, fallback")
    print("   Step 5: ✓ Real API integrations")
    
    print("\n🎯 System Capabilities:")
    print("   • 5 different tools (Calculator, WebSearch, Weather, ImageAnalyzer, +custom)")
    print("   • Intelligent tool selection")
    print("   • Tool chaining for complex queries")
    print("   • Automatic retry and fallback")
    print("   • Caching for performance")
    print("   • Configuration management")
    print("   • Execution planning and tracking")
    
    print("\n💡 Ready for Production!")
    print("   The system now has all core features needed for real-world use.")
    print("   You can easily add new tools by extending the Tool base class.")
    
    print("\n📚 To add a real API:")
    print("   1. Get API key from provider")
    print("   2. Set in config: config.set('service.api_key', 'your_key')")
    print("   3. Install required library (requests, etc.)")
    print("   4. Implement real API call in tool's execute method")
    
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()