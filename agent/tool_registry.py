from typing import Dict, Any, List, Optional
import sys
import os

from ..core.tool_base import Tool

class ToolRegistry:

    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self._keyword_map: Dict[str, List[str]] = {}

    def register_tool(self, tool: Tool) -> None:

        tool_name = tool.name

        if tool_name in self.tools:
            print(f"Warning: Tool {tool_name} already registered.\nOverwriting.")

        self.tools[tool_name] = tool

        keywords = tool.get_keywords()

        for keyword in keywords:
            keyword_lower = keyword.lower()
            if keyword_lower not in self._keyword_map:
                self._keyword_map[keyword_lower] = []

            if tool_name not in self._keyword_map[keyword_lower]:
                self._keyword_map[keyword_lower].append(tool_name)

        print(f"✓ Registered tool: {tool_name}")

    def unregister_tool(self, tool_name: str) -> bool:

        if tool_name in self.tools:
            del self.tools[tool_name]

            #Clean up keyword map
            for keyword, tools in list(self._keyword_map.items()):
                if tool_name in tools:
                    tools.remove(tool_name)

                if not tools:
                    del self._keyword_map[keyword]

            print(f"✓ Unregistered tool: {tool_name}")
            return True
        
        return False
    
    def get_tool(self, tool_name: str) -> Optional[Tool]:

        return self.tools.get(tool_name)
    
    def list_tools(self) -> List[str]:

        return list(self.tools.keys())
    
    def select_tool(self, query: str) -> Optional[str]:

        query_lower = query.lower()

        #Count keyword matches for each tool
        tool_scores: Dict[str, int] = {}

        for keyword, tool_names in self._keyword_map.items():
            if keyword in query_lower:
                for tool_name in tool_names:
                    tool_scores[tool_name] = tool_scores.get(tool_name, 0) + 1

        #Return tool with the highest score
        if tool_scores:
            best_tool = max(tool_scores, key=tool_scores.get)
            return best_tool
        
        return None
    
    def get_tool_info(self, tool_name: str) -> Optional[Dict [str, Any]]:
        tool = self.get_tool(tool_name)

        if not tool:
            return None
        
        return {
            'name': tool.name,
            'description': tool.get_description(),
            'parameters': tool.get_parameters(),
            'keywords': tool.get_keywords()
        }
    
    def get_all_tools_info(self) -> List[Dict[str, Any]]:

        return [self.get_tool_info(name) for name in self.list_tools()]
    
    def __len__(self) -> int:
        #Return the number of registered tools.
        return len(self.tools)
    
    def __repr__(self) -> str:
        return f"ToolRegistry(tools={len(self.tools)})"