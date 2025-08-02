"""
Chat history management with explicit separation of OpenAI and display histories.
Handles the dual requirements of OpenAI API (complete tool call history) vs UI display (filtered content).
"""

from typing import List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum


class AgentState(Enum):
    IDLE = "idle"
    AWAITING_TEST_ANSWER = "awaiting_test_answer"
    AWAITING_TOOL_INPUT = "awaiting_tool_input"


@dataclass
class ToolState:
    tool_name: str
    tool_call_id: str
    state: dict
    iteration: int = 0
    
    def is_complete(self) -> bool:
        return self.iteration >= self.state.get("n_iterations", 1)


class ChatHistory:
    """
    Manages conversation history with explicit separation between OpenAI API requirements
    and UI display requirements.
    """
    
    def __init__(self):
        self.openai_history: List[Dict] = []  # Complete history for API calls
        self.display_history: List[Dict] = []  # Filtered history for UI display
    
    def add_user_message(self, content: str) -> None:
        """Add user message to both histories."""
        msg = {"role": "user", "content": content}
        self.openai_history.append(msg)
        self.display_history.append(msg)
    
    def add_assistant_message(self, content: str) -> None:
        """Add assistant message to both histories."""
        msg = {"role": "assistant", "content": content}
        self.openai_history.append(msg)
        self.display_history.append(msg)
    
    def add_tool_call(self, tool_call: Dict) -> None:
        """Add tool call to OpenAI history only (not displayed in UI)."""
        self.openai_history.append({
            "role": "assistant",
            "content": None,
            "tool_calls": [tool_call]
        })
    
    def add_tool_result(self, tool_call_id: str, result: str) -> None:
        """Add tool result to OpenAI history only (not displayed in UI)."""
        self.openai_history.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": result
        })
    
    def get_openai_history(self) -> List[Dict]:
        """Get complete history for OpenAI API calls."""
        return self.openai_history.copy()
    
    def get_display_history(self) -> List[Dict]:
        """Get filtered history for UI display."""
        return self.display_history.copy()
    
    def add_system_message(self, content: str) -> None:
        """Add system message to both histories."""
        msg = {"role": "system", "content": content}
        self.openai_history.append(msg)
        self.display_history.append(msg)
    
    def clear(self) -> None:
        """Clear both histories."""
        self.openai_history.clear()
        self.display_history.clear() 