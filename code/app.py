
import streamlit as st
from agent import safe_run_agent
from models.chat_history import ChatHistory, ToolState
from utils.debug_utils import log_agent_call, log_agent_result, validate_history_consistency
from utils.analysis import create_retention_distribution_chart, graph_recent_test_sessions, get_basic_stats
        

# ── 0. Title ────────────────────────────────────────────────
st.title("🗣️ Vocab-Study Assistant")


# ── 1. Session State ───────────────────────────────────────

# Initialize session state with new architecture
if "chat_history" not in st.session_state:
    st.session_state.chat_history = ChatHistory()
    st.session_state.chat_history.add_system_message(
        "Hey, what would you like to learn today?"
    )

if "tool_state" not in st.session_state:
    st.session_state.tool_state = None

# ── 2. Sidebar ─────────────────────────────────────────────

# Add test sessions chart
st.sidebar.subheader("📈 Recent Test Sessions")
try:
    sessions_chart = graph_recent_test_sessions()
    if sessions_chart:
        st.sidebar.plotly_chart(sessions_chart, use_container_width=True)
    else:
        st.sidebar.info("No test sessions found.")
        
except Exception as e:
    st.sidebar.error(f"Error loading test sessions: {e}")
    


# Sidebar with both charts
st.sidebar.subheader("📊 Retention Analysis")
try:
    chart = create_retention_distribution_chart()
    if chart:
        st.sidebar.plotly_chart(chart, use_container_width=True)
    else:
        st.sidebar.info("No words with test history found.")
        
except Exception as e:
    st.sidebar.error(f"Error loading retention analysis: {e}")


st.sidebar.subheader("🔍 Quick Stats")
try:
    chart = get_basic_stats()
    if chart:
        st.sidebar.plotly_chart(chart, use_container_width=True)
    else:
        st.sidebar.info("Install plotly for visual stats: `pip install plotly`")
        
except Exception as e:
    st.sidebar.error(f"Error loading stats: {e}")


col1, col2 = st.sidebar.columns([0.2, 0.8])
with col1:
    if st.button("🔄", key="refresh_chart", help="Refresh Charts"):
        st.rerun()


# ── 3. Chat Messages ───────────────────────────────────────

for msg in st.session_state.chat_history.get_display_history():
    avatar = "🧑‍💻" if msg["role"] == "user" else "👾"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# Handle user input
if user_msg := st.chat_input("Type a message…"):
    # Add user message to display immediately for better UX
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(user_msg)
    
    # Log the agent call for debugging
    log_agent_call(user_msg, st.session_state.tool_state)
    
    # Process with agent (this will add the user message to history)
    result = safe_run_agent(
        history=st.session_state.chat_history,
        user_input=user_msg,
        tool_state=st.session_state.tool_state
    )
    
    # Log the result for debugging
    log_agent_result(result)
    
    # Update tool state based on result
    st.session_state.tool_state = result.get("tool_state")
    
    # Handle streaming results (like system diagnostics meltdown)
    if result.get("status") == "stream":
        messages = result.get("messages", [])
        
        # Create a streaming message container
        with st.chat_message("assistant", avatar="👾"):
            # Use st.write_stream for proper streaming with delays
            def stream_messages():
                import time
                import random
                
                for msg in messages:
                    if msg.strip():  # Only stream non-empty messages
                        # Add random delay for dramatic effect
                        time.sleep(random.uniform(0.5, 2.0))
                        yield msg + "\n"
            
            # Stream the messages
            st.write_stream(stream_messages)
            
            # Note: The agent has already added the message to history
    else:
        # Normal result - rerun to update the display
        st.rerun()


