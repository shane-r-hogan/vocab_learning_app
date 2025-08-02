"""
Debug utilities for monitoring agent state and history.
"""

import json
from typing import Dict, Any
from models.chat_history import ChatHistory, ToolState


def print_chat_history_debug(history: ChatHistory, tool_state: ToolState = None) -> None:
    """Print debug information about chat history and tool state."""
    print("=== CHAT HISTORY DEBUG ===")
    print(f"OpenAI History Length: {len(history.openai_history)}")
    print(f"Display History Length: {len(history.display_history)}")
    
    if tool_state:
        print(f"Tool State: {tool_state.tool_name}")
        print(f"Tool Iteration: {tool_state.iteration}")
        print(f"Tool State Data: {json.dumps(tool_state.state, indent=2, default=str)}")
    else:
        print("Tool State: None")
    
    print("=== DISPLAY HISTORY ===")
    for i, msg in enumerate(history.display_history):
        print(f"{i}: {msg['role']}: {msg['content'][:100]}...")
    
    print("=== OPENAI HISTORY ===")
    for i, msg in enumerate(history.openai_history):
        if msg.get("tool_calls"):
            print(f"{i}: {msg['role']}: TOOL_CALLS: {msg['tool_calls']}")
        elif msg.get("tool_call_id"):
            print(f"{i}: {msg['role']}: TOOL_RESULT: {msg['content'][:100]}...")
        else:
            print(f"{i}: {msg['role']}: {msg['content'][:100]}...")
    print("========================")


def validate_history_consistency(history: ChatHistory) -> bool:
    """Validate that the history is internally consistent."""
    issues = []
    
    # Check that display history is a subset of OpenAI history
    display_roles = [msg["role"] for msg in history.display_history]
    openai_roles = [msg["role"] for msg in history.openai_history]
    
    # Display history should only contain user, assistant, system
    for role in display_roles:
        if role not in ["user", "assistant", "system"]:
            issues.append(f"Invalid role in display history: {role}")
    
    # OpenAI history should contain all display history messages
    display_content = [(msg["role"], msg["content"]) for msg in history.display_history]
    openai_content = [(msg["role"], msg["content"]) for msg in history.openai_history if msg.get("content")]
    
    for role, content in display_content:
        if (role, content) not in openai_content:
            issues.append(f"Display message not found in OpenAI history: {role}: {content[:50]}...")
    
    if issues:
        print("=== HISTORY VALIDATION ISSUES ===")
        for issue in issues:
            print(f"❌ {issue}")
        return False
    
    print("✅ History validation passed")
    return True


def log_agent_call(user_input: str, tool_state: ToolState = None) -> None:
    """Log agent call for debugging."""
    print(f"🤖 Agent called with:")
    print(f"   User input: {user_input}")
    if tool_state:
        print(f"   Tool state: {tool_state.tool_name} (iteration {tool_state.iteration})")
    else:
        print(f"   Tool state: None")


def log_agent_result(result: Dict[str, Any]) -> None:
    """Log agent result for debugging."""
    print(f"📤 Agent result:")
    print(f"   Status: {result['status']}")
    
    if result['status'] == "stream":
        messages = result.get("messages", [])
        print(f"   Messages: {len(messages)} messages to stream")
        if messages:
            print(f"   First message: {messages[0][:100]}...")
    else:
        message = result.get("message", "No message")
        print(f"   Message: {message[:100]}...")
    
    if result.get("tool_state"):
        print(f"   Tool state: {result['tool_state'].tool_name}")
    else:
        print(f"   Tool state: None") 