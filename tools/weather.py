# project3_multi_tool_agent_with_routing/tools/weather.py
"""
Weather tool wrapper for OpenWeatherMap — concrete Tool implementation.
Implements the abstract Tool API expected by the framework:
 - execute(...)
 - get_description()
 - get_keywords()
 - get_parameters()
"""

from typing import Dict, Any, Optional, List
import requests
import os

# Import Tool base class (package-relative)
try:
    from ..core.tool_base import Tool
except Exception:
    # fallback for ad-hoc runs (not recommended long-term)
    import sys
    _here = os.path.dirname(os.path.abspath(__file__))
    _project_root = os.path.dirname(_here)
    if _project_root not in sys.path:
        sys.path.insert(0, _project_root)
    from core.tool_base import Tool  # type: ignore

def _get_real_weather(api_key: str, city: str, units: str = "celsius") -> Dict[str, Any]:
    """Call OpenWeatherMap and return a normalized dict."""
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        'q': city,
        'appid': api_key,
        'units': 'metric' if units == 'celsius' else 'imperial'
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    return {
        'location': data.get('name'),
        'temperature': data['main']['temp'],
        'feels_like': data['main']['feels_like'],
        'description': data['weather'][0]['description'] if data.get('weather') else None,
        'humidity': data['main'].get('humidity'),
        'wind_speed': data.get('wind', {}).get('speed'),
        'raw': data,
    }

class Weather(Tool):
    """Concrete Weather tool.

    The framework expects:
      - execute(...) -> performs the tool action and returns a result dict
      - get_description() -> short string describing the tool
      - get_keywords() -> list of keywords used for routing
      - get_parameters() -> dict describing accepted parameters and defaults
    """

    name = "Weather"
    description = "Get current weather for a specified city (via OpenWeatherMap)."

    def __init__(self, use_mock: Optional[bool] = None, config: Optional[Dict[str, Any]] = None):
        # Call base init if present and store config for lookups.
        try:
            super().__init__(config=config)
        except TypeError:
            # If base Tool __init__ signature differs, set config manually
            self.config = config or {}

    # --- Abstract method implementations expected by the framework ---

    def execute(self, *args, **params) -> Dict[str, Any]:
        """
        Execute weather lookup.
        Accepts:
        - positional: execute("Tokyo") or execute("Weather in Tokyo")
        - dict positional: execute({"city": "Tokyo"})
        - keyword: execute(city="Tokyo", units="celsius")
        - mixed

        Returns dict: {'success': True, 'result': {...}} or {'success': False, 'error': ...}
        """
        import os
        import re
        from typing import Any

        # --- 1) collect city & units from args/params ---
        city = None
        if args:
            first = args[0]
            if isinstance(first, str):
                city = first
            elif isinstance(first, dict):
                params.update(first)

        # then check kwargs
        city = city or params.get("city") or params.get("location") or params.get("q")
        units = params.get("units") or params.get("unit") or params.get("units", "celsius")
        if isinstance(units, str):
            units = units.lower()

        # --- 2) normalize natural language queries to extract the city ---
        if isinstance(city, str):
            q = city.strip()
            # common patterns: "weather in Tokyo", "what is the weather in Tokyo?", "weather: Tokyo"
            q_lower = q.lower()

            # Pattern: "what's the weather in X", "what is the weather in X", "weather in X"
            m = re.search(r"(?:what(?:'s| is)?\s+the\s+)?weather(?:\s+in)?[:\s\-]*([^?;]+)\??", q_lower, flags=re.I)
            if m:
                extracted = m.group(1).strip()
                if extracted:
                    # preserve case from original q: find substring in original
                    # fallback to extracted lowercased if exact match not found
                    start = q_lower.find(extracted)
                    if start != -1:
                        city = q[start:start + len(extracted)].strip()
                    else:
                        city = extracted.strip()
            else:
                # If not matching pattern, try "in <city>" anywhere
                m2 = re.search(r"\bin\s+([A-Za-z0-9 ,\-]+)$", q, flags=re.I)
                if m2:
                    city = m2.group(1).strip()
                else:
                    # If query contains colon, take part after colon
                    if ":" in q:
                        city = q.split(":", 1)[1].strip()
                    else:
                        # fallback: if the query is something like "Tokyo" or "Tokyo, JP" keep it
                        city = q.strip()

            # final cleanup: remove common trailing words/punctuation
            city = city.strip(" ?!.")
            # if still looks like "weather" or empty, clear it
            if not city or re.fullmatch(r"weather", city, flags=re.I):
                city = None

        # --- 3) require city (unless caller expects different behaviour) ---
        if not city:
            return {
                "success": False,
                "error": "Missing required parameter: city (could not parse from query)",
                "tool": getattr(self, "name", "Weather")
            }

        # --- 4) resolve API key ---
        api_key = None
        if hasattr(self, "config") and isinstance(self.config, dict):
            api_key = self.config.get("weather.api_key")
        if not api_key:
            api_key = os.environ.get("OPENWEATHER_API_KEY")

        # --- 5) if no API key: return deterministic mock data for tests ---
        if not api_key:
            mock_location = city
            mock_temp = 20.0 if units in ("celsius", "metric") else 68.0
            mock_result = {
                "location": mock_location,
                "temperature": mock_temp,
                "feels_like": mock_temp - 1.0,
                "description": "clear sky (mock)",
                "humidity": 50,
                "wind_speed": 3.5,
                "units": units,
                "mock": True,
            }
            return {"success": True, "result": mock_result}

        # --- 6) call real API and wrap response ---
        try:
            data = _get_real_weather(api_key=api_key, city=city, units=("metric" if units in ("celsius", "metric") else "imperial"))
            # ensure we return standardized wrapper
            return {"success": True, "result": data}
        except Exception as e:
            # include the original exception message (requests.HTTPError will include status/404)
            return {"success": False, "error": f"Execution error: {str(e)}", "tool": getattr(self, "name", "Weather")}



    def get_description(self) -> str:
        """Return a short human-readable description of the tool."""
        return self.description

    def get_keywords(self) -> List[str]:
        """Return keywords used by the routing/selection logic to match this tool."""
        return ["weather", "forecast", "temperature", "wind", "humidity", "feels like"]

    def get_parameters(self) -> Dict[str, Any]:
        """Return parameter schema / defaults used by the agent planner."""
        return {
            "city": {"type": "string", "required": True, "description": "City name or 'city,country'"},
            "units": {"type": "string", "required": False, "default": "celsius",
                      "description": "Units: 'celsius' or 'imperial'/'fahrenheit'"},
        }

    # Convenience alias used in some older code paths
    def run(self, city: str, units: str = "celsius") -> Dict[str, Any]:
        return self.execute(city=city, units=units)
