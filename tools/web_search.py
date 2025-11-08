# project3_multi_tool_agent_with_routing/tools/web_search.py
"""
Web search tool with real SERP API integration and mock fallback.
"""

from typing import Dict, Any, List, Optional
import sys
import os
import logging

# Ensure package-relative imports work when module used as package
from ..core.tool_base import Tool
from ..core.config import get_config
from ..core.cache import get_cache

try:
    import requests
except Exception:
    requests = None  # we'll handle missing requests gracefully

LOG = logging.getLogger(__name__)


class WebSearch(Tool):
    """
    Web search tool for finding information online.

    - Real API calls to SerpAPI when configured
    - Mock data fallback (for testing without API key)
    - Caching to reduce API calls
    """

    def __init__(self, use_mock: Optional[bool] = None):
        super().__init__()
        self.config = get_config() or {}
        self.cache = get_cache()
        self.max_query_length = 500

        # Determine if we should use mock
        if use_mock is not None:
            self.use_mock = bool(use_mock)
        else:
            api_key = (self.config.get("search.api_key")
                       or os.environ.get("SERPAPI_API_KEY")
                       or os.environ.get("SEARCH_API_KEY"))
            self.use_mock = (not api_key) or bool(self.config.get("general.use_mock", False))

        # Minimal mock DB
        self.mock_results = {
            "python": [
                {
                    "title": "Welcome to Python.org",
                    "snippet": "The official home of the Python Programming Language.",
                    "url": "https://www.python.org/",
                },
                {
                    "title": "Python Tutorial - W3Schools",
                    "snippet": "Well organized and easy to understand Web building tutorials with lots of examples of how to use Python.",
                    "url": "https://www.w3schools.com/python/",
                },
                {
                    "title": "Learn Python - Free Interactive Python Tutorial",
                    "snippet": "Learn Python, one of the most popular programming languages in the world, for free.",
                    "url": "https://www.learnpython.org/",
                },
            ],
            "weather": [
                {
                    "title": "Weather.com - Local Weather Forecast",
                    "snippet": "Get the latest weather forecasts, maps, news and alerts on The Weather Channel.",
                    "url": "https://weather.com/",
                },
                {
                    "title": "National Weather Service",
                    "snippet": "Official U.S. government weather forecasts, warnings, and observations.",
                    "url": "https://www.weather.gov/",
                },
            ],
            "ai": [
                {
                    "title": "Artificial Intelligence - Wikipedia",
                    "snippet": "Artificial intelligence is intelligence demonstrated by machines, as opposed to natural intelligence displayed by animals.",
                    "url": "https://en.wikipedia.org/wiki/Artificial_intelligence",
                },
                {
                    "title": "What is AI? Artificial Intelligence Explained",
                    "snippet": "AI refers to systems that can perform tasks that would typically require human intelligence.",
                    "url": "https://www.ibm.com/topics/artificial-intelligence",
                },
            ],
        }

        # Tool metadata
        self.name = "WebSearch"

    # -------------------------
    # Public API
    # -------------------------
    def execute(self, query: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a web search query.

        Args:
            query: Search query string
            max_results: Maximum number of results to return (default: 3)
            engine: Search engine to use ('google' or 'bing', default: 'google')

        Returns:
            Dict with success status and search results/error
        """
        try:
            validation_error = self._validate_query(query)
            if validation_error:
                return {"success": False, "error": validation_error, "tool": self.name}

            max_results = int(kwargs.get("max_results", 3))
            engine = kwargs.get("engine", "google").lower()

            cache_key = f"search:{engine}:{query}:{max_results}"
            cached = self.cache.get(cache_key)
            if cached:
                cached_copy = dict(cached)
                cached_copy["cached"] = True
                return cached_copy

            # Choose path
            if self.use_mock:
                results = self._mock_search(query, max_results)
                source = "mock"
            else:
                results = self._real_search(query, max_results, engine)
                source = "serpapi"

            res = {
                "success": True,
                "result": results,
                "query": query,
                "tool": self.name,
                "result_count": len(results),
                "cached": False,
                "source": source,
            }

            # Cache for 10 minutes
            try:
                self.cache.set(cache_key, res, ttl=600)
            except Exception:
                LOG.debug("Cache set failed", exc_info=True)

            return res

        except Exception as e:
            LOG.exception("Search execution error")
            return {"success": False, "error": f"Search error: {str(e)}", "query": query, "tool": self.name}

    # -------------------------
    # Validation
    # -------------------------
    def _validate_query(self, query: str) -> Optional[str]:
        if not query or not query.strip():
            return "Empty search query"
        if len(query) > self.max_query_length:
            return f"Query too long (max {self.max_query_length} chars)"
        return None

    # -------------------------
    # Real SERP API call
    # -------------------------
    def _real_search(self, query: str, max_results: int, engine: str) -> List[Dict[str, str]]:
        """
        Perform real search using SerpAPI.
        Uses config['search.api_key'] or SERPAPI_API_KEY env var.
        """
        api_key = self.config.get("search.api_key") or os.environ.get("SERPAPI_API_KEY") or os.environ.get("SEARCH_API_KEY")

        if not api_key:
            LOG.warning("No SERP API key found; falling back to mock results")
            return self._mock_search(query, max_results)

        if requests is None:
            LOG.warning("'requests' not installed; falling back to mock results")
            return self._mock_search(query, max_results)

        # Build request for SerpAPI
        url = "https://serpapi.com/search"
        params = {
            "q": query,
            "api_key": api_key,
            "engine": engine,  # SerpAPI accepts engine param
            "num": max_results,
        }

        try:
            resp = requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.RequestException as e:
            LOG.warning("SERP API request failed: %s", e)
            return self._mock_search(query, max_results)
        except ValueError:
            LOG.warning("SERP API returned invalid JSON")
            return self._mock_search(query, max_results)

        # Parse common SerpAPI shapes. Prefer organic_results.
        results: List[Dict[str, str]] = []

        # Primary: organic_results
        organic = data.get("organic_results") or data.get("organic") or []
        for item in organic:
            if len(results) >= max_results:
                break
            title = item.get("title") or item.get("position") or "No title"
            snippet = item.get("snippet") or item.get("snippet_text") or item.get("description") or ""
            url_item = item.get("link") or item.get("url") or item.get("cached_page_link") or ""
            results.append({"title": title, "snippet": snippet, "url": url_item})

        # Fallback parsing: knowledge_graph / top_results
        if len(results) < max_results:
            # SerpAPI may include "top_results" or "knowledge_graph"
            top = data.get("top_results") or data.get("top_result") or []
            for item in (top if isinstance(top, list) else [top]):
                if len(results) >= max_results:
                    break
                title = item.get("title", "No title")
                snippet = item.get("snippet", "")
                url_item = item.get("link") or item.get("url") or ""
                results.append({"title": title, "snippet": snippet, "url": url_item})

        # Final fallback: "answer_box" style or simple fields
        if len(results) < max_results:
            answer_box = data.get("answer_box") or {}
            if isinstance(answer_box, dict):
                title = answer_box.get("title") or answer_box.get("snippet") or ""
                url_item = answer_box.get("link") or ""
                if title or url_item:
                    results.append({"title": title or "Answer", "snippet": answer_box.get("snippet", ""), "url": url_item})

        # If still empty, fallback to mock generator
        if not results:
            return self._mock_search(query, max_results)

        return results[:max_results]

    # -------------------------
    # Mock search
    # -------------------------
    def _mock_search(self, query: str, max_results: int) -> List[Dict[str, str]]:
        query_lower = query.lower()
        for keyword, mock_results in self.mock_results.items():
            if keyword in query_lower:
                return mock_results[:max_results]
        # generic mock results
        return [
            {
                "title": f"Search result {i+1} for \"{query}\"",
                "snippet": "This is a mock search result. In production, this would be real data from SERP API.",
                "url": f"https://example.com/result{i+1}",
            }
            for i in range(max_results)
        ]

    # -------------------------
    # Metadata
    # -------------------------
    def get_description(self) -> str:
        source = "mock data" if self.use_mock else "SerpAPI"
        return f"Web search tool for finding information on the internet. Data source: {source}"

    def get_parameters(self) -> Dict[str, str]:
        return {
            "query": "Search query string",
            "max_results": "Maximum number of results to return (default: 3)",
            "engine": 'Search engine: "google" or "bing" (default: google)',
        }

    def get_keywords(self) -> List[str]:
        return [
            "search",
            "find",
            "look up",
            "google",
            "web",
            "internet",
            "what is",
            "who is",
            "where is",
            "when is",
            "how to",
            "information",
        ]
