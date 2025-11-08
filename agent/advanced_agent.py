"""
agent/advanced_agent.py
Advanced agent with tool chaining, retry logic, and fallback strategies.
"""

from typing import Dict, Any, List, Optional
import time
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from .tool_registry import ToolRegistry
from .agent_orchestrator import Agent, AgentResponse
from .execution_plan import ExecutionPlan, StepStatus


class AdvancedAgent(Agent):
    """
    Enhanced agent with advanced capabilities:
    - Tool chaining (multi-step execution)
    - Automatic retry logic
    - Fallback strategies
    - Execution planning
    """
    
    def __init__(
        self,
        registry: ToolRegistry,
        max_retries: int = 2,
        retry_delay: float = 0.5
    ):
        """
        Initialize the advanced agent.
        
        Args:
            registry: ToolRegistry with available tools
            max_retries: Maximum number of retries per step
            retry_delay: Delay between retries in seconds
        """
        super().__init__(registry)
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.enable_chaining = True
        self.enable_fallback = True
        self.execution_plans: List[ExecutionPlan] = []
    
    def run_with_plan(
        self,
        query: str,
        show_plan: bool = True,
        **kwargs
    ) -> AgentResponse:
        """
        Execute a query with an execution plan.
        
        Args:
            query: User query
            show_plan: Whether to print the execution plan
            **kwargs: Additional parameters for tools
            
        Returns:
            AgentResponse with results
        """
        # Create execution plan
        plan = self._create_execution_plan(query)
        self.execution_plans.append(plan)
        
        if show_plan:
            plan.print_plan()
        
        # Execute the plan
        result = self._execute_plan(plan, **kwargs)
        
        if show_plan:
            print("\n" + "─" * 60)
            plan.print_plan()
        
        return result
    
    def _create_execution_plan(self, query: str) -> ExecutionPlan:
        """
        Create an execution plan for a query.
        Determines if chaining is needed.
        
        Args:
            query: User query
            
        Returns:
            ExecutionPlan with steps
        """
        plan = ExecutionPlan(query)
        
        # Check if this is a chain-able query
        # Look for patterns like "search X and calculate Y"
        query_lower = query.lower()
        
        if self.enable_chaining and ' and ' in query_lower:
            # Split into sub-queries
            parts = query_lower.split(' and ')
            
            for i, part in enumerate(parts, 1):
                part = part.strip()
                tool_name = self.registry.select_tool(part)
                
                if tool_name:
                    description = f"Execute {tool_name} for: {part[:40]}..."
                    plan.add_step(tool_name, part, description)
        else:
            # Single step execution
            tool_name = self.registry.select_tool(query)
            
            if tool_name:
                processed_query = self._preprocess_query(query, tool_name)
                description = f"Execute {tool_name}"
                plan.add_step(tool_name, processed_query, description)
            else:
                # No tool found - add a placeholder step
                plan.add_step(
                    "None",
                    query,
                    "No appropriate tool found"
                )
        
        return plan
    
    def _execute_plan(
        self,
        plan: ExecutionPlan,
        **kwargs
    ) -> AgentResponse:
        """
        Execute an execution plan with retry logic.
        
        Args:
            plan: ExecutionPlan to execute
            **kwargs: Additional parameters
            
        Returns:
            AgentResponse with final results
        """
        results = []
        
        for step_index, step in enumerate(plan.steps):
            if self.verbose:
                print(f"\n🔄 Executing step {step.step_number}...")
            
            # Execute step with retry
            step_result = self._execute_step_with_retry(
                plan,
                step_index,
                **kwargs
            )
            
            if step_result['success']:
                results.append(step_result['result'])
            else:
                # Step failed - check if we should continue
                if not self._should_continue_after_failure(plan, step_index):
                    # Return early with failure
                    return AgentResponse(
                        success=False,
                        error=f"Step {step.step_number} failed: {step.error}",
                        tool_used=step.tool_name,
                        query=plan.query
                    )
        
        # All steps completed
        if plan.is_successful():
            # Combine results
            final_result = results[-1] if results else None
            
            return AgentResponse(
                success=True,
                result=final_result,
                tool_used=f"{len(plan.steps)} tools" if len(plan.steps) > 1 else plan.steps[0].tool_name,
                query=plan.query
            )
        else:
            return AgentResponse(
                success=False,
                error="Execution plan failed",
                query=plan.query
            )
    
    def _execute_step_with_retry(
        self,
        plan: ExecutionPlan,
        step_index: int,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute a single step with retry logic.
        
        Args:
            plan: ExecutionPlan
            step_index: Index of the step to execute
            **kwargs: Additional parameters
            
        Returns:
            Dict with success status and result/error
        """
        step = plan.steps[step_index]
        
        for attempt in range(self.max_retries + 1):
            # Mark step as running
            plan.mark_step_running(step_index)
            
            if attempt > 0:
                if self.verbose:
                    print(f"  🔁 Retry attempt {attempt}/{self.max_retries}")
                plan.increment_retry(step_index)
                time.sleep(self.retry_delay)
            
            # Get the tool
            tool = self.registry.get_tool(step.tool_name)
            
            if not tool:
                plan.mark_step_failed(step_index, f"Tool '{step.tool_name}' not found", 0.0)
                
                # Try fallback if enabled
                if self.enable_fallback and attempt == 0:
                    fallback_result = self._try_fallback(plan, step_index, **kwargs)
                    if fallback_result:
                        return fallback_result
                
                return {'success': False, 'error': f"Tool '{step.tool_name}' not found"}
            
            # Execute the tool
            start_time = time.time()
            
            try:
                tool_result = tool.execute(step.query, **kwargs)
                execution_time = time.time() - start_time
                
                if tool_result.get('success'):
                    # Success!
                    plan.mark_step_success(
                        step_index,
                        tool_result.get('result'),
                        execution_time
                    )
                    
                    if self.verbose:
                        print(f"  ✅ Step {step.step_number} succeeded")
                    
                    return {
                        'success': True,
                        'result': tool_result.get('result')
                    }
                else:
                    # Tool returned an error
                    error = tool_result.get('error', 'Unknown error')
                    
                    if attempt == self.max_retries:
                        # Final attempt failed
                        plan.mark_step_failed(step_index, error, execution_time)
                        
                        if self.verbose:
                            print(f"  ❌ Step {step.step_number} failed after {attempt + 1} attempts")
                        
                        # Try fallback
                        if self.enable_fallback:
                            fallback_result = self._try_fallback(plan, step_index, **kwargs)
                            if fallback_result:
                                return fallback_result
                        
                        return {'success': False, 'error': error}
            
            except Exception as e:
                execution_time = time.time() - start_time
                error = f"Execution error: {str(e)}"
                
                if attempt == self.max_retries:
                    plan.mark_step_failed(step_index, error, execution_time)
                    return {'success': False, 'error': error}
        
        # Should not reach here
        return {'success': False, 'error': 'Max retries exceeded'}
    
    def _try_fallback(
        self,
        plan: ExecutionPlan,
        step_index: int,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        """
        Try a fallback strategy for a failed step.
        
        Currently implements:
        - Alternative tool selection based on keywords
        
        Args:
            plan: ExecutionPlan
            step_index: Index of the failed step
            **kwargs: Additional parameters
            
        Returns:
            Dict with success/error or None if no fallback available
        """
        step = plan.steps[step_index]
        
        if self.verbose:
            print(f"  🔀 Attempting fallback for step {step.step_number}")
        
        # Get all tools that match the query
        query_lower = step.query.lower()
        matching_tools = []
        
        for tool_name, tool in self.registry.tools.items():
            if tool_name == step.tool_name:
                continue  # Skip the failed tool
            
            keywords = tool.get_keywords()
            if any(kw.lower() in query_lower for kw in keywords):
                matching_tools.append(tool_name)
        
        # Try alternative tools
        for alt_tool_name in matching_tools:
            if self.verbose:
                print(f"    Trying alternative: {alt_tool_name}")
            
            alt_tool = self.registry.get_tool(alt_tool_name)
            
            try:
                start_time = time.time()
                result = alt_tool.execute(step.query, **kwargs)
                execution_time = time.time() - start_time
                
                if result.get('success'):
                    if self.verbose:
                        print(f"    ✅ Fallback succeeded with {alt_tool_name}")
                    
                    # Update the step
                    step.tool_name = alt_tool_name
                    plan.mark_step_success(step_index, result.get('result'), execution_time)
                    
                    return {
                        'success': True,
                        'result': result.get('result')
                    }
            except Exception:
                continue
        
        if self.verbose:
            print(f"    ❌ No fallback available")
        
        return None
    
    def _should_continue_after_failure(
        self,
        plan: ExecutionPlan,
        failed_step_index: int
    ) -> bool:
        """
        Determine if execution should continue after a step failure.
        
        Currently always returns False (stop on first failure).
        Could be enhanced to allow optional steps.
        
        Args:
            plan: ExecutionPlan
            failed_step_index: Index of the failed step
            
        Returns:
            True if should continue, False otherwise
        """
        return False
    
    def get_last_execution_plan(self) -> Optional[ExecutionPlan]:
        """Get the most recent execution plan."""
        return self.execution_plans[-1] if self.execution_plans else None
    
    def configure(
        self,
        enable_chaining: bool = None,
        enable_fallback: bool = None,
        max_retries: int = None,
        retry_delay: float = None
    ) -> None:
        """
        Configure agent behavior.
        
        Args:
            enable_chaining: Enable/disable tool chaining
            enable_fallback: Enable/disable fallback strategies
            max_retries: Maximum retry attempts
            retry_delay: Delay between retries
        """
        if enable_chaining is not None:
            self.enable_chaining = enable_chaining
        if enable_fallback is not None:
            self.enable_fallback = enable_fallback
        if max_retries is not None:
            self.max_retries = max_retries
        if retry_delay is not None:
            self.retry_delay = retry_delay
        
        if self.verbose:
            print(f"🔧 Agent configured:")
            print(f"   Chaining: {self.enable_chaining}")
            print(f"   Fallback: {self.enable_fallback}")
            print(f"   Max retries: {self.max_retries}")
            print(f"   Retry delay: {self.retry_delay}s")

    def _preprocess_query(self, query, *args, **kwargs) -> str:
        """
        Normalize the incoming user query before routing/planning.

        Backwards-compatible: accepts extra positional/keyword args (ignored),
        and always returns the normalized query string.

        This keeps existing callers working whether they pass:
        - _preprocess_query(query)
        - _preprocess_query(query, some_metadata)
        - _preprocess_query(query, key=value)

        Normalization currently only strips whitespace; expand later if needed.
        """
        if not isinstance(query, str):
            query = str(query)
        normalized = query.strip()
        return normalized
