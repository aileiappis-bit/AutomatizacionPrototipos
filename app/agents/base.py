from abc import ABC, abstractmethod
from typing import Any
from pydantic import BaseModel


class AgentResult(BaseModel):
    name: str
    payload: dict[str, Any]
    warnings: list[str] = []


class BaseAgent(ABC):
    name: str

    @abstractmethod
    async def run(self, state: dict[str, Any]) -> AgentResult:
        """Execute the agent and return a state patch."""
