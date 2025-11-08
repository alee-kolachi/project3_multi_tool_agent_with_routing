from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class StepStatus(Enum):
    """Status of an execution step."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"

@dataclass
class ExecutionStep:
    """Represents a single step in an execution plan"""

    step_number: int
    tool_name: str
    query: str
    description: str
    status: StepStatus = StepStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0.0
    retry_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert step to dictionary."""
        return {
            'step_number': self.step_number,
            'tool_name': self.tool_name,
            'query': self.query,
            'description': self.description,
            'status': self.status.value,
            'result': self.result,
            'error': self.error,
            'execution_time': self.execution_time,
            'retry_count': self.retry_count
        }
    
    def __repr__(self) -> str:
        return f"Step {self.step_number}: {self.tool_name} [{self.status.value}]"
    

class ExecutionPlan:
    """Manages a multi-step execution plan.
    Tracks steps, their execution, and overall plan status.
    """

    def __init__(self, query: str):
        self.query = query
        self.steps: List[ExecutionStep] = []
        self.current_step_index = 0

    def add_step(
            self,
            tool_name: str,
            query: str,
            description: str
    ) -> ExecutionStep:
        
        step = ExecutionStep(
            step_number=len(self.steps) + 1,
            tool_name=tool_name,
            query=query,
            description=description
        )

        self.steps.append(step)
        return step
    
    def get_current_step(self) -> Optional[ExecutionStep]:
        """Get the current step being executed."""
        if 0 <= self.current_step_index < len(self.steps):
            return self.steps[self.current_step_index]
        return None
    
    def advance_step(self) -> bool:
        """
        Move to the next step.
        
        Returns:
            True if advanced, False if no more steps
        """
        if self.current_step_index < len(self.steps) - 1:
            self.current_step_index += 1
            return True
        return False
    
    def mark_step_running(self, step_index: int) -> None:
        """Mark a step as running."""
        if 0 <= step_index < len(self.steps):
            self.steps[step_index].status = StepStatus.RUNNING
    
    def mark_step_success(
        self,
        step_index: int,
        result: Any,
        execution_time: float
    ) -> None:
        """Mark a step as successful."""
        if 0 <= step_index < len(self.steps):
            step = self.steps[step_index]
            step.status = StepStatus.SUCCESS
            step.result = result
            step.execution_time = execution_time
    
    def mark_step_failed(
        self,
        step_index: int,
        error: str,
        execution_time: float
    ) -> None:
        """Mark a step as failed."""
        if 0 <= step_index < len(self.steps):
            step = self.steps[step_index]
            step.status = StepStatus.FAILED
            step.error = error
            step.execution_time = execution_time
    
    def increment_retry(self, step_index: int) -> None:
        """Increment the retry count for a step."""
        if 0 <= step_index < len(self.steps):
            self.steps[step_index].retry_count += 1
    
    def get_step_count(self) -> int:
        """Get the total number of steps."""
        return len(self.steps)
    
    def is_complete(self) -> bool:
        """Check if all steps are complete (success or failed)."""
        return all(
            step.status in [StepStatus.SUCCESS, StepStatus.FAILED, StepStatus.SKIPPED]
            for step in self.steps
        )
    
    def is_successful(self) -> bool:
        """Check if all steps succeeded."""
        return all(
            step.status == StepStatus.SUCCESS
            for step in self.steps
        )
    
    def get_failed_steps(self) -> List[ExecutionStep]:
        """Get all failed steps."""
        return [step for step in self.steps if step.status == StepStatus.FAILED]
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the execution plan."""
        return {
            'query': self.query,
            'total_steps': len(self.steps),
            'completed_steps': sum(
                1 for s in self.steps
                if s.status in [StepStatus.SUCCESS, StepStatus.FAILED]
            ),
            'successful_steps': sum(1 for s in self.steps if s.status == StepStatus.SUCCESS),
            'failed_steps': sum(1 for s in self.steps if s.status == StepStatus.FAILED),
            'total_execution_time': sum(s.execution_time for s in self.steps),
            'is_complete': self.is_complete(),
            'is_successful': self.is_successful()
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert plan to dictionary."""
        return {
            'query': self.query,
            'steps': [step.to_dict() for step in self.steps],
            'current_step_index': self.current_step_index,
            'summary': self.get_summary()
        }
    
    def print_plan(self) -> None:
        """Print a formatted execution plan."""
        print(f"\n📋 Execution Plan for: '{self.query}'")
        print(f"   Total steps: {len(self.steps)}\n")
        
        for step in self.steps:
            status_icon = {
                StepStatus.PENDING: "⏳",
                StepStatus.RUNNING: "🔄",
                StepStatus.SUCCESS: "✅",
                StepStatus.FAILED: "❌",
                StepStatus.SKIPPED: "⏭️"
            }.get(step.status, "❓")
            
            print(f"   {status_icon} Step {step.step_number}: {step.description}")
            print(f"      Tool: {step.tool_name}")
            
            if step.status == StepStatus.SUCCESS:
                result_str = str(step.result)[:50]
                print(f"      Result: {result_str}...")
            elif step.status == StepStatus.FAILED:
                print(f"      Error: {step.error}")
            
            if step.retry_count > 0:
                print(f"      Retries: {step.retry_count}")
            
            print()
    
    def __repr__(self) -> str:
        return f"ExecutionPlan(steps={len(self.steps)}, complete={self.is_complete()})"
