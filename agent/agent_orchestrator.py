from typing import Dict, Any, List, Optional
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from .tool_registry import ToolRegistry


class AgentResponse:

    def __init__(
            self,
            success: bool,
            result: Any = None,
            error: str = None,
            tool_used: str = None,
            query: str = None,
            execution_time: float = 0.0
    ):
        self.success = success
        self.result = result
        self.error = error
        self.tool_used = tool_used
        self.query = query
        self.execution_time = execution_time
        self.timestamp = datetime.now()


    def to_dict(self) -> Dict[str, Any]:
        """Convert response to dictionaary"""

        return {
            'success': self.success,
            'result': self.result,
            'error': self.error,
            'tool_used': self.tool_used,
            'query': self.query,
            'execution_time': self.execution_time,
            'timestamp': self.timestamp.isoformat()
        }
    
    def __repr__(self) -> str:
        if self.success:
            return f"AgentResponse(success=True, tool={self.tool_used}, result={self.result})"
        else:
            return f"AgentResponse(success=False, error='{self.error}')"

class Agent:
    """
    Main agent orchestrator that coordinates tool selection and execution
    
    The agent:
    1. Receives user queries
    2. Selects appropriate tools
    3. Executes tools with error handling
    4. Maintains conversation history
    5. Provides fallback responses
    """        

    def __init__(self, registry: ToolRegistry):
        self.registry = registry
        self.history: List[AgentResponse] = []
        self.verbose = False

    def run(self, query: str, **kwargs) -> AgentResponse:
        import time
        start_time = time.time()

        if self.verbose:
            print(f"\nAgent received query: '{query}'")

        if not query or not query.strip():
            response = AgentResponse(
                success=False,
                error="Empty query provided",
                query=query
            )
            self._add_to_history(response)
            return response
        
        tool_name = self.registry.select_tool(query)

        if not tool_name:
            if self.verbose:
                print("!!! No tool matched the query")

            response = AgentResponse (
                success=False,
                error="No appropriate tool found for this query",
                query=query
            )
            self._add_to_history(response)
            return response
        
        if self.verbose:
            print(f" - Selected tool: {tool_name}")

        tool = self.registry.get_tool(tool_name)
        if not tool:
            response = AgentResponse(
                success=False,
                error=f"Tool '{tool_name}' not found in registry",
                query=query,
                tool_used=tool_name
            )
            self._add_to_histroy(response)
            return response
        
        processed_query = self._process_query(query, tool_name)

        if self.verbose:
            print(f" -> Executing: {tool_name}.execute('{processed_query})")

        try:
            tool_result = tool.execute(processed_query, **kwargs)
            execution_time = time.time() - start_time

            #6. Create response based on tool result
            if tool_result.get('success'):
                response = AgentResponse(
                    success=True,
                    result=tool_result.get('result'),
                    tool_used=tool_name,
                    query=query,
                    execution_time=execution_time
                )

                if self.verbose:
                    print(f" - Success! Result: {response.result}")
            else:
                response = AgentResponse(
                    success=False,
                    error=tool_result.get("error", "Unknown error"),
                    tool_used=tool_name,
                    query=query,
                    execution_time=execution_time
                )
                if self.verbose:
                    print(f" x Tool error: {response.error}")

        except Exception as e:
            execution_time = time.time() - start_time
            response = AgentResponse(
                success=False,
                error=f"Execution error: {str(e)}",
                tool_used=tool_name,
                query=query,
                execution_time=execution_time
            )
            if self.verbose:
                print(f" x Execution error: {str(e)}")
            
        self._add_to_history(response)

        return response
    
    def _process_query(self, query: str, tool_name: str) -> str:
        query = query.strip()

        if tool_name == "Calculator":
                        # Remove common phrases
            remove_phrases = [
                'calculate', 'compute', 'what is', 'what\'s',
                'how much is', 'solve', 'evaluate'
            ]
            
            query_lower = query.lower()
            for phrase in remove_phrases:
                if query_lower.startswith(phrase):
                    query = query[len(phrase):].strip()
                    break
            
            # Remove question marks and trailing punctuation
            query = query.rstrip('?!.')
        
        # For WebSearch, remove "search for", "find", etc.
        elif tool_name == "WebSearch":
            remove_phrases = [
                'search for', 'search', 'find', 'look up',
                'look for', 'google', 'web search'
            ]
            
            query_lower = query.lower()
            for phrase in remove_phrases:
                if query_lower.startswith(phrase):
                    query = query[len(phrase):].strip()
                    break
        
        return query



    
    def _add_to_history(self, response: AgentResponse) -> None:
        """Add a response to the conversation history."""
        self.history.append(response)

    def get_history(self, limit: Optional[int] = None) -> List[AgentResponse]:
        if limit:
            return self.history[-limit:]
        return self.history.copy()
    
    def clear_history(self) -> None:
        self.history.clear()
        if self.verbose:
            print(f" History cleared")

    def get_stats(self) -> Dict[str, Any]:
        if not self.history:
            return{
                'total_queries': 0,
                'successful_queries': 0,
                'failed_queries': 0,
                'tools_used': 0,
                'average_execution_time': 0
            }
        
        total = len(self.history)
        successful = sum(1 for r in self.history if r.success)
        failed = total - successful

        #Count tool usage
        tools_used = {}
        for response in self.history:
            if response.tool_used:
                tools_used[response.tool_used] = tools_used.get(response.tool_used, 0) + 1

        avg_time = sum(r.execution_time for r in self.history) / total

        return {
            'total_queries': total,
            'successful_queries': successful,
            'failed_queries': failed,
            'success_rate': f"{(successful/total)*100:.1f}%",
            'tools_used': tools_used,
            'average_execution_time': f"{avg_time:.4f}s"
        }

    def set_verbose(self, verbose: bool) -> None:
        self.verbose = verbose
        if verbose:
            print(" Verbose mode enabled")
        else:
            print(" Verbose mode disabled")

