"""
Agent Components
================

Agent components for tool management and orchestration.

Classes:
--------

ToolRegistry
------------
Central registry for managing all available tools.
- Register/unregister tools dynamically
- Select tools based on query keywords
- List and inspect available tools

Agent
-----
Basic agent orchestrator for executing tools.
- Automatic tool selection
- Query preprocessing
- Error handling
- History tracking

AdvancedAgent
-------------
Enhanced agent with advanced capabilities (extends Agent).
- Tool chaining (multi-step execution)
- Automatic retry logic
- Fallback strategies
- Execution planning

AgentResponse
-------------
Structured response object from agent execution.
- Success status
- Result data
- Error information
- Execution metadata

ExecutionPlan
-------------
Multi-step execution plan for complex operations.
- Track step status
- Monitor execution progress
- Get plan summaries

ExecutionStep
-------------
Represents a single step in an execution plan.

StepStatus
----------
Enum for execution step statuses (PENDING, RUNNING, SUCCESS, FAILED, SKIPPED).

Example Usage:
--------------
>>> from agent import AdvancedAgent, ToolRegistry
>>> from tools import Calculator, WebSearch
>>> 
>>> # Setup
>>> registry = ToolRegistry()
>>> registry.register_tool(Calculator())
>>> registry.register_tool(WebSearch())
>>> 
>>> # Create agent
>>> agent = AdvancedAgent(registry)
>>> 
>>> # Simple query
>>> response = agent.run("Calculate 10 + 5")
>>> print(response.result)  # 15
>>> 
>>> # Tool chaining
>>> response = agent.run_with_plan("Search for Python and calculate 2 + 2")
>>> 
>>> # Configure agent
>>> agent.configure(max_retries=3, enable_fallback=True)
>>> 
>>> # Get statistics
>>> stats = agent.get_stats()
>>> print(stats['success_rate'])

Architecture:
-------------
ToolRegistry: Manages tools
     ↓
Agent: Basic orchestration
     ↓
AdvancedAgent: Advanced features (retry, chaining, fallback)
     ↓
ExecutionPlan: Multi-step planning
"""

from .tool_registry import ToolRegistry
from .agent_orchestrator import Agent, AgentResponse
from .advanced_agent import AdvancedAgent
from .execution_plan import ExecutionPlan, ExecutionStep, StepStatus

__all__ = [
    'ToolRegistry',
    'Agent',
    'AgentResponse',
    'AdvancedAgent',
    'ExecutionPlan',
    'ExecutionStep',
    'StepStatus',
]

# Version info
__version__ = "1.0.0"

# Quick setup function
def create_agent_with_all_tools():
    """
    Create an AdvancedAgent with all available tools registered.
    
    Returns:
        AdvancedAgent: Agent instance with all tools
        
    Example:
        >>> agent = create_agent_with_all_tools()
        >>> response = agent.run("Calculate 5 * 5")
    """
    from tools import create_all_tools
    
    registry = ToolRegistry()
    for tool in create_all_tools():
        registry.register_tool(tool)
    
    return AdvancedAgent(registry)