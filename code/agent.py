"""
Minimal tool-calling agent
──────────────────────────
• Three tools wired to the OpenAI API
• Plain chat fallback
"""

from __future__ import annotations
from typing import TypedDict, NotRequired, List, Dict, Optional
from openai import OpenAI
import json
import logging
from datetime import datetime
from tools.test import run_test, evaluate_answer, update_word_score
from tools.test import TESTS, DefinitionFromWordTest, WordFromDefinitionTest, UseWordInSentenceTest, SynonymInSentenceTest
from tools.learn import run_random_learn
from tools.vocab import add_word, delete_word, get_vocab
from dotenv import load_dotenv
from models.chat_history import ChatHistory, ToolState, AgentState
from tools.help_tool import augment_tools_with_helper_function, help_tools
from tools.test import save_test_session
from utils.llm import get_simpler_synonym, create_sentence_from_synonym
import time
import random

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# ── 1. Typed argument schemas ────────────────────────────────────────────────
class RunTestArgs(TypedDict, total=False):
    n_iterations: int  # defaults to 5 if omitted

class RunLearnArgs(TypedDict, total=False):
    n_words: NotRequired[int]  # defaults to None if omitted

class AddWordArgs(TypedDict):
    word: str
    definition: NotRequired[str]


class DeleteWordArgs(TypedDict):
    word: str


# ── 2. OpenAI tool specs ─────────────────────────────────────────────────────
TOOLS: List[dict] = [
    {
        "type": "function",
        "function": {
            "name": "run_test",
            "description": "Quiz the user on stored vocabulary words.",
            "parameters": {
                "type": "object",
                "properties": {
                    "n_iterations": {
                        "type": "integer",
                        "description": "How many questions to ask (default 5).",
                    }
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_learn",
            "description": "Learn new vocabulary words.",
            "parameters": {
                "type": "object",
                "properties": {
                    "n_words": {
                        "type": "integer",
                        "description": "How many words to learn (default depends on the learn type, you don't need to specify this unless the user asks for a specific number).",
                    }
                },
                "required": [],
            }
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add_word",
            "description": "Add a new word (and optional full definition) to the vocabulary list.",
            "parameters": {
                "type": "object",
                "properties": {
                    "word": {
                        "type": "string",
                        "description": "The word to store.",
                    },
                    "definition": {
                        "type": "string",
                        "description": "Complete definition supplied by the user, if any.",
                    },
                },
                "required": ["word"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_word",
            "description": "Remove a word from the vocabulary list (use cautiously).",
            "parameters": {
                "type": "object",
                "properties": {
                    "word": {
                        "type": "string",
                        "description": "The word to delete.",
                    },
                },
                "required": ["word"],
            },
        },
    },
]

TOOLS = augment_tools_with_helper_function(TOOLS)

# ── 3. Local tool back-ends (stubbed) ────────────────────────────────────────

LOCAL_TOOL_MAP = {
    "run_test": run_test,
    "run_learn": run_random_learn,
    "add_word": add_word,
    "delete_word": delete_word,
    "help_tools": help_tools
}

# ── 4. Chat loop helper ──────────────────────────────────────────────────────
def _call_model(messages: list[dict], **kw):
    """Call OpenAI API with error handling."""
    try:
        client = OpenAI()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            **kw,
        )
        return response.choices[0].message
    except Exception as e:
        logger.error(f"OpenAI API call failed: {e}")
        raise


# ── 5. Plug-and-play runner ──────────────────────────────────────────────────
def run_tool_calling_agent() -> None:
    """CLI loop. Type Ctrl-C to exit."""
    system_msg = {
        "role": "system",
        "content": (
            "You are a helpful vocab-study assistant. "
            "Call tools when appropriate; otherwise reply normally."
        ),
    }
    history = [system_msg]

    try:
        while True:
            user = input("👤  ")
            history.append({"role": "user", "content": user})

            assistant = _call_model(history, tools=TOOLS, tool_choice="auto")
            history.append(assistant)

            # If the model decided to use a tool…
            if assistant.tool_calls:
                for call in assistant.tool_calls:
                    fn = LOCAL_TOOL_MAP[call.function.name]
                    args = json.loads(call.function.arguments or "{}")
                    result = fn(**args)

                    history.append(
                        {
                            "role": "tool",
                            "tool_call_id": call.id,
                            "content": result,
                        }
                    )

                # …ask the model to finish its thought
                assistant = _call_model(history)
                history.append(assistant)

            print(f"🤖 {assistant.content}")

    except KeyboardInterrupt:
        print("\n[exiting]")


def safe_run_agent(
    history: ChatHistory,
    user_input: str = None,
    tool_state: ToolState = None
) -> dict:
    """
    Wrapper with error handling for agent execution.
    
    Args:
        history: ChatHistory instance
        user_input: User's message (optional if resuming tool)
        tool_state: Current tool state (optional for normal messages)
    
    Returns:
        dict with status, message, and optional tool_state
    """
    try:
        return run_agent(history, user_input, tool_state)
    except Exception as e:
        logger.error(f"Agent error: {e}")
        return {
            "status": "error",
            "message": "Sorry, something went wrong. Please try again.",
            "tool_state": None
        }


def run_agent(
    history: ChatHistory,
    user_input: str = None,
    tool_state: ToolState = None
) -> dict:
    """
    Main agent execution with improved state management.
    
    Args:
        history: ChatHistory instance
        user_input: User's message
        tool_state: Current tool state if resuming a tool
    
    Returns:
        dict with keys:
        - status: 'awaiting_input', 'done', or 'error'
        - message: assistant message or question
        - tool_state: ToolState if awaiting input
    """
    logger.debug(f"Agent called with tool_state: {tool_state}")
    
    # If resuming a tool (e.g., a test question)
    if tool_state and tool_state.tool_name == "run_test":
        return _resume_test_tool(history, tool_state, user_input)
    
    # Otherwise, process normal message
    return _process_normal_message(history, user_input)


def _resume_test_tool(history: ChatHistory, tool_state: ToolState, user_input: str) -> dict:
    """Handle test tool continuation with proper history management."""
    logger.debug(f"Resuming test tool: iteration {tool_state.iteration}")
    
    # Extract state
    iteration = tool_state.iteration
    n_iterations = tool_state.state["n_iterations"]
    score = tool_state.state["score"]
    test_obj = tool_state.state["test_obj"]
    question = tool_state.state["question"]
    correct_answer = tool_state.state["correct_answer"]

    # Add user's answer to history
    history.add_user_message(user_input)

    # Evaluate user answer
    is_correct, feedback = evaluate_answer(question, user_input, correct_answer)
    update_word_score(test_obj.word, is_correct)
    score += int(is_correct)
    iteration += 1
    
    msg = f"{'Correct!' if is_correct else 'Incorrect.'} {feedback}"
    logger.debug(f"Answer evaluation: {msg}, Score: {score}/{n_iterations}")
    
    # Add feedback to history
    history.add_assistant_message(msg)
    
    if iteration >= n_iterations:
        # Test complete
        percent = (score / n_iterations) * 100
        session_data = {
            "date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "score": percent,
            "correct": score,
            "total": n_iterations
        }
        save_test_session(session_data)
        final_msg = f"Test complete! Final score: {percent}%"
        history.add_assistant_message(final_msg)
        return {"status": "done", "message": final_msg, "tool_state": None}
    
    # Generate next question
    test_type = random.choice(TESTS)
    test_obj = test_type.create()
    q, a = _get_test_question_and_answer(test_obj)
    logger.debug(f"Next test question: {q}")
    
    # Add the next question to history
    history.add_assistant_message(q)
    
    # Update tool state
    updated_tool_state = ToolState(
        tool_name="run_test",
        tool_call_id=tool_state.tool_call_id,
        state={
            "iteration": iteration,
            "n_iterations": n_iterations,
            "score": score,
            "test_type": test_type,
            "test_obj": test_obj,
            "question": q,
            "correct_answer": a
        },
        iteration=iteration
    )
    
    return {
        "status": "awaiting_input",
        "message": q,
        "tool_state": updated_tool_state
    }


def _process_normal_message(history: ChatHistory, user_input: str) -> dict:
    """Process normal chat message with potential tool calls."""
    logger.debug(f"Processing normal message: {user_input}")
    
    # Add user message to history
    history.add_user_message(user_input)
    
    # Call OpenAI with complete history
    assistant = _call_model(history.get_openai_history(), tools=TOOLS, tool_choice="auto")
    
    if getattr(assistant, "tool_calls", None):
        # Handle tool calls
        for call in assistant.tool_calls:
            if call.function.name == "run_test":
                return _handle_test_tool_call(history, call)
            else:
                return _handle_other_tool_call(history, call)
    else:
        # Normal response
        history.add_assistant_message(assistant.content)
        return {"status": "done", "message": assistant.content, "tool_state": None}


def _handle_test_tool_call(history: ChatHistory, call) -> dict:
    """Handle run_test tool call specifically."""
    args = json.loads(call.function.arguments or "{}")
    n_iterations = args.get("n_iterations", 5)
    logger.debug(f"Starting test with {n_iterations} iterations")
    
    # Add tool call to OpenAI history
    history.add_tool_call({
        "id": call.id,
        "type": "function",
        "function": {"name": call.function.name, "arguments": call.function.arguments}
    })
    
    # Add tool result to close the tool call
    history.add_tool_result(call.id, f"Test started with {n_iterations} questions")
    
    # Generate first question
    test_type = random.choice(TESTS)
    test_obj = test_type.create()
    q, a = _get_test_question_and_answer(test_obj)
    logger.debug(f"First test question: {q}")
    
    # Create tool state
    tool_state = ToolState(
        tool_name="run_test",
        tool_call_id=call.id,
        state={
            "iteration": 0,
            "n_iterations": n_iterations,
            "score": 0,
            "test_type": test_type,
            "test_obj": test_obj,
            "question": q,
            "correct_answer": a
        },
        iteration=0
    )
    
    # Add the first question to display history
    history.add_assistant_message(q)
    
    return {
        "status": "awaiting_input",
        "message": q,
        "tool_state": tool_state
    }


def _handle_other_tool_call(history: ChatHistory, call) -> dict:
    """Handle non-test tool calls."""
    fn = LOCAL_TOOL_MAP[call.function.name]
    args = json.loads(call.function.arguments or "{}")
    
    # Add tool call to OpenAI history
    history.add_tool_call({
        "id": call.id,
        "type": "function",
        "function": {"name": call.function.name, "arguments": call.function.arguments}
    })
    
    # Execute tool
    result = fn(**args)
    
    # Handle list results (like system_diagnostics meltdown)
    if isinstance(result, list):
        # Add tool result to OpenAI history (as a single string)
        result_str = "\n".join([msg for msg in result if msg.strip()])
        history.add_tool_result(call.id, result_str)
        
        # Get final assistant message after tool execution
        assistant = _call_model(history.get_openai_history())
        
        # Add each message individually to display history for streaming effect
        for msg in result:
            if msg.strip():
                history.add_assistant_message(msg)
        
        # Add the assistant's response as the final message
        history.add_assistant_message(assistant.content)
        
        # Return the messages for streaming display
        return {"status": "stream", "messages": result, "tool_state": None}
    else:
        # Normal string result - add to history and get assistant response
        result_str = str(result)
        history.add_tool_result(call.id, result_str)
        
        # Get final assistant message
        assistant = _call_model(history.get_openai_history())
        history.add_assistant_message(assistant.content)
        
        return {"status": "done", "message": assistant.content, "tool_state": None}


def _get_test_question_and_answer(test_obj):
    """Extract question and answer from test object."""
 
    if isinstance(test_obj, DefinitionFromWordTest):
        q = f"Define '{test_obj.word}'?"
        a = get_vocab()[test_obj.word]['Definition']
    elif isinstance(test_obj, WordFromDefinitionTest):
        q = f"Which word matches this definition? DEFINITION: {get_vocab()[test_obj.word]['Definition']}\nOPTIONS: {[test_obj.word] + test_obj.additional_words}"
        a = test_obj.word
    elif isinstance(test_obj, UseWordInSentenceTest):
        q = f"Use the word '{test_obj.word}' in a sentence."
        a = get_vocab()[test_obj.word]['Definition']
    elif isinstance(test_obj, SynonymInSentenceTest):
        synonym = get_simpler_synonym(test_obj.word)
        sentence = create_sentence_from_synonym(synonym=synonym, original_word=test_obj.word)
        q = f"Which word matches the highlighted word in this sentence? SENTENCE: {sentence}\nOPTIONS: {[test_obj.word] + test_obj.additional_words}"
        a = test_obj.word
    else:
        q, a = "", ""
    
    return q, a