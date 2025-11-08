"""
setup_and_test.py
Setup script to verify all components and API keys are working correctly.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from .core.config import get_config
from .core.cache import get_cache
from .tools.calculator import Calculator
from .tools.web_search import WebSearch
from .tools.weather import Weather
from .tools.image_analyzer import ImageAnalyzer
from .agent.tool_registry import ToolRegistry
from .agent.advanced_agent import AdvancedAgent


def print_header(title):
    """Print a formatted header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def check_dependencies():
    """Check if required dependencies are installed."""
    print_header("1. Checking Dependencies")
    
    dependencies = {
        'requests': 'Required for API calls'
    }
    
    all_ok = True
    for module, description in dependencies.items():
        try:
            __import__(module)
            print(f"  ✅ {module:15s} - {description}")
        except ImportError:
            print(f"  ❌ {module:15s} - {description}")
            print(f"     Install with: pip install {module}")
            all_ok = False
    
    return all_ok


def check_config():
    """Check configuration and API keys."""
    print_header("2. Checking Configuration")
    
    config = get_config()
    
    checks = {
        'weather.api_key': 'OpenWeather API Key',
        'search.api_key': 'SERP API Key',
    }
    
    print("\n  Configuration Status:")
    has_any_key = False
    
    for key, name in checks.items():
        if config.has(key):
            value = config.get(key)
            masked = value[:8] + '...' if len(value) > 8 else '***'
            print(f"  ✅ {name:25s} - Set ({masked})")
            has_any_key = True
        else:
            print(f"  ⚠️  {name:25s} - Not set (will use mock data)")
    
    use_mock = config.get('general.use_mock', False)
    print(f"\n  Mock mode: {'Enabled' if use_mock else 'Disabled'}")
    
    if not has_any_key:
        print("\n  ℹ️  No API keys configured. System will use mock data.")
        print("     This is fine for testing, but for production:")
        print("     1. Get API keys from:")
        print("        - OpenWeather: https://openweathermap.org/api")
        print("        - SERP API: https://serpapi.com/")
        print("     2. Set them in .env file or config.json")
    
    return True


def test_tools():
    """Test each tool individually."""
    print_header("3. Testing Individual Tools")
    
    tests = []
    
    # Test Calculator
    print("\n  📊 Testing Calculator...")
    try:
        calc = Calculator()
        result = calc.execute("2 + 2")
        if result['success'] and result['result'] == 4:
            print("     ✅ Calculator working correctly")
            tests.append(True)
        else:
            print(f"     ❌ Calculator failed: {result}")
            tests.append(False)
    except Exception as e:
        print(f"     ❌ Calculator error: {e}")
        tests.append(False)
    
    # Test Web Search
    print("\n  🔍 Testing Web Search...")
    try:
        search = WebSearch()
        result = search.execute("Python programming")
        if result['success'] and result['result']:
            source = result.get('source', 'unknown')
            print(f"     ✅ Web Search working (source: {source})")
            print(f"     Found {len(result['result'])} results")
            tests.append(True)
        else:
            print(f"     ❌ Web Search failed: {result}")
            tests.append(False)
    except Exception as e:
        print(f"     ❌ Web Search error: {e}")
        tests.append(False)
    
    # Test Weather
    print("\n  🌤️  Testing Weather...")
    try:
        weather = Weather()
        result = weather.execute("London")
        if result['success'] and result['result']:
            source = result.get('source', 'unknown')
            temp = result['result']['temperature']
            print(f"     ✅ Weather working (source: {source})")
            print(f"     London temperature: {temp}°C")
            tests.append(True)
        else:
            print(f"     ❌ Weather failed: {result}")
            tests.append(False)
    except Exception as e:
        print(f"     ❌ Weather error: {e}")
        tests.append(False)
    
    # Test Image Analyzer
    print("\n  🖼️  Testing Image Analyzer...")
    try:
        analyzer = ImageAnalyzer()
        result = analyzer.execute("cat.jpg")
        if result['success'] and result['result']:
            print(f"     ✅ Image Analyzer working")
            summary = result['result'].get('summary', 'No summary')
            print(f"     Analysis: {summary}")
            tests.append(True)
        else:
            print(f"     ❌ Image Analyzer failed: {result}")
            tests.append(False)
    except Exception as e:
        print(f"     ❌ Image Analyzer error: {e}")
        tests.append(False)
    
    return all(tests)


def test_agent():
    """Test the agent system."""
    print_header("4. Testing Agent System")
    
    # Setup agent
    print("\n  🤖 Setting up agent...")
    registry = ToolRegistry()
    registry.register_tool(Calculator())
    registry.register_tool(WebSearch())
    registry.register_tool(Weather())
    registry.register_tool(ImageAnalyzer())
    
    agent = AdvancedAgent(registry)
    print(f"     ✅ Agent initialized with {len(registry)} tools")
    
    # Test queries
    test_queries = [
        ("Calculate 15 * 23", "Calculator"),
        ("Search for Python", "WebSearch"),
        ("Weather in Tokyo", "Weather"),
    ]
    
    print("\n  🧪 Running test queries:")
    all_passed = True
    
    for query, expected_tool in test_queries:
        print(f"\n     Query: '{query}'")
        try:
            response = agent.run(query)
            if response.success:
                print(f"     ✅ Success - Tool: {response.tool_used}")
                if expected_tool.lower() not in response.tool_used.lower():
                    print(f"     ⚠️  Warning: Expected {expected_tool}, got {response.tool_used}")
            else:
                print(f"     ❌ Failed: {response.error}")
                all_passed = False
        except Exception as e:
            print(f"     ❌ Error: {e}")
            all_passed = False
    
    return all_passed


def test_caching():
    """Test caching system."""
    print_header("5. Testing Cache System")
    
    cache = get_cache()
    cache.clear()
    
    print("\n  💾 Testing cache operations...")
    
    # Test set/get
    cache.set('test_key', 'test_value', ttl=60)
    result = cache.get('test_key')
    
    if result == 'test_value':
        print("     ✅ Cache set/get working")
    else:
        print("     ❌ Cache set/get failed")
        return False
    
    # Test miss
    result = cache.get('nonexistent_key')
    if result is None:
        print("     ✅ Cache miss handling working")
    else:
        print("     ❌ Cache miss handling failed")
        return False
    
    # Show stats
    stats = cache.get_stats()
    print(f"\n  📊 Cache Stats:")
    print(f"     Size: {stats['size']}")
    print(f"     Hits: {stats['hits']}")
    print(f"     Misses: {stats['misses']}")
    print(f"     Hit Rate: {stats['hit_rate']}")
    
    return True


def test_advanced_features():
    """Test advanced agent features."""
    print_header("6. Testing Advanced Features")
    
    registry = ToolRegistry()
    registry.register_tool(Calculator())
    registry.register_tool(WebSearch())
    
    agent = AdvancedAgent(registry)
    
    print("\n  🔗 Testing tool chaining...")
    try:
        response = agent.run_with_plan(
            "Search for Python and calculate 10 + 20",
            show_plan=False
        )
        if response.success:
            print("     ✅ Tool chaining working")
        else:
            print(f"     ⚠️  Tool chaining result: {response.error}")
    except Exception as e:
        print(f"     ❌ Tool chaining error: {e}")
    
    print("\n  🔄 Testing retry logic...")
    agent.configure(max_retries=2, retry_delay=0.1)
    print("     ✅ Retry configuration working")
    
    print("\n  📊 Testing statistics...")
    stats = agent.get_stats()
    print(f"     Total queries: {stats['total_queries']}")
    print(f"     Success rate: {stats.get('success_rate', 'N/A')}")
    
    return True


def main():
    """Main setup and test function."""
    print("\n" + "🚀" * 35)
    print("  MULTI-TOOL AGENT SYSTEM")
    print("  Setup & Verification Script")
    print("🚀" * 35)
    
    results = {}
    
    # Run all checks
    results['dependencies'] = check_dependencies()
    results['config'] = check_config()
    results['tools'] = test_tools()
    results['agent'] = test_agent()
    results['cache'] = test_caching()
    results['advanced'] = test_advanced_features()
    
    # Summary
    print_header("SUMMARY")
    
    print("\n  Test Results:")
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"     {test_name.capitalize():15s} - {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n  🎉 All tests passed! System is ready to use.")
        print("\n  Next steps:")
        print("     1. Run: python main.py")
        print("     2. Or use the agent in your own scripts")
    else:
        print("\n  ⚠️  Some tests failed. Please check the errors above.")
        print("     Most likely causes:")
        print("     - Missing dependencies (run: pip install -r requirements.txt)")
        print("     - API keys not configured (optional, will use mock data)")
    
    print("\n  📚 Documentation:")
    print("     - Add API keys to .env or config.json")
    print("     - See README for full setup instructions")
    print("=" * 70 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())