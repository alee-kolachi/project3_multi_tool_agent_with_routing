from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import re

class Tool(ABC):
    """
    Abstract base class for all the tools in the system.
    Each tool must implement execute() and provide metradeta.
    """

    def __init__(self):
        self.name = self.__class__.__name__

    @abstractmethod
    def execute(self, query: str, **kwargs) -> Dict[str, Any]:
        """
        Execute the tool with the given query.
        
        Args:
            query: The input query/command for the tool
            **kwargs: Additional parameters specific to the tool

        Returns:
            Dict with 'success', 'result', and optional 'error' keys.
        """

        pass

    @abstractmethod
    def get_description(self) -> str:
        """
        Return a description of what this tool does.
        Used by the agent to decide when to use this tool.
        """
        pass

    @abstractmethod
    def get_parameters(self) -> Dict[str, str]:
        """
        Return a description of the parameters this tool accepts.
        """
        pass

    @abstractmethod
    def get_keywords(self) -> list[str]:
        """
        Return keywords that suggest this tool should be used.
        Used for simple keyword-based tool selection.
        """
        pass










from abc import ABC, abstractmethod
from typing import Dict, Any

class Tool(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def execute(self, query: str, **kwargs) -> Dict[str, Any]:
        pass

    @abstractmethod
    def get_description(self) -> str:
        pass

    @abstractmethod
    def get_parameters(self) -> Dict[str, str]:
        pass

    @abstractmethod
    def get_keywords(self) -> list[str]:
        pass
