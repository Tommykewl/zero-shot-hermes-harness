import streamlit as st
import requests
import json
import uuid
from datetime import datetime

def display_chat_interface():
    """Display the main chat interface for querying the FIR agent."""
    
    # Chat container
    chat_container = st.container()
    
    # Display chat messages
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                # Display any associated data or visualizations
                if "data" in message and message["data"]:
                    with st.expander("View Data", expanded=False):
                        st.json(message["data"])
                if "viz" in message and message["viz"]:
                    st.info("Visualization would appear here (Phase 2)")
    
    # Chat input
    if prompt := st.chat_input("Ask about FIR data..."):
        # Add user message to chat history
        user_message = {
            "role": "user",
            "content": prompt,
            "timestamp": datetime.now().isoformat(),
            "id": str(uuid.uuid4())
        }
        st.session_state.messages.append(user_message)
        
        # Display user message immediately
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt)
        
        # Get response from backend
        with st.spinner("Analyzing..."):
            try:
                response = requests.post(
                    f"{st.session_state.api_base_url}/runs",
                    json={
                        "text": prompt,
                        "instruction": "You are a helpful police data analyst. Answer questions about FIR data based on the database query results."
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Extract response content
                    output_text = result.get("output_text", "No response generated")
                    status = result.get("status", "unknown")
                    
                    # Prepare assistant message
                    assistant_message = {
                        "role": "assistant",
                        "content": output_text,
                        "timestamp": datetime.now().isoformat(),
                        "id": str(uuid.uuid4()),
                        "data": result.get("data", {}),
                        "viz": result.get("visualization", None)
                    }
                    
                    st.session_state.messages.append(assistant_message)
                    
                    # Display assistant message
                    with chat_container:
                        with st.chat_message("assistant"):
                            st.markdown(output_text)
                            if result.get("data"):
                                with st.expander("View Data", expanded=False):
                                    st.json(result["data"])
                            if result.get("visualization"):
                                st.info("Visualization would appear here (Phase 2)")
                else:
                    error_msg = f"Error: Backend returned status {response.status_code}"
                    st.error(error_msg)
                    # Add error message to chat
                    error_message = {
                        "role": "assistant",
                        "content": error_msg,
                        "timestamp": datetime.now().isoformat(),
                        "id": str(uuid.uuid4())
                    }
                    st.session_state.messages.append(error_message)
                    
            except requests.exceptions.RequestException as e:
                error_msg = f"Error connecting to backend: {str(e)}"
                st.error(error_msg)
                # Add error message to chat
                error_message = {
                    "role": "assistant",
                    "content": error_msg,
                    "timestamp": datetime.now().isoformat(),
                    "id": str(uuid.uuid4())
                }
                st.session_state.messages.append(error_message)

def initialize_chat_state():
    """Initialize chat-related session state."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "api_base_url" not in st.session_state:
        st.session_state.api_base_url = "http://localhost:8001"