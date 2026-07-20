import streamlit as st

def display_session_management():
    """Display session management controls in the sidebar."""
    with st.sidebar:
        st.header("Session Management")
        
        # Session info
        if "session_id" not in st.session_state:
            st.session_state.session_id = None
        
        if st.session_state.session_id:
            st.info(f"Session ID: {st.session_state.session_id}")
        else:
            st.info("No active session")
        
        # New session button
        if st.button("New Session"):
            st.session_state.session_id = None
            st.session_state.messages = []
            st.session_state.session_initialized = False
            st.rerun()
        
        # Session info expander
        with st.expander("Session Info", expanded=False):
            if st.session_state.get("messages"):
                st.write(f"Messages in session: {len(st.session_state.messages)}")
                if st.session_state.messages:
                    first_msg = st.session_state.messages[0]
                    last_msg = st.session_state.messages[-1]
                    st.write(f"Started: {first_msg.get('timestamp', 'Unknown')[:19]}")
                    st.write(f"Last activity: {last_msg.get('timestamp', 'Unknown')[:19]}")
            else:
                st.write("No messages in session")
        
        # Clear chat button
        if st.button("Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
        
        # API Configuration
        st.header("API Configuration")
        api_url = st.text_input(
            "API Base URL", 
            value=st.session_state.get("api_base_url", "http://localhost:8000"),
            help="Base URL for the FIR agent API"
        )
        if api_url != st.session_state.get("api_base_url"):
            st.session_state.api_base_url = api_url
            st.rerun()
        
        # Export controls (Phase 2 feature - stub)
        st.header("Export Options")
        st.button("Export Report (PDF)", disabled=True, help="Feature available in Phase 2")
        st.button("Export Report (Excel)", disabled=True, help="Feature available in Phase 2")

def initialize_session_state():
    """Initialize session-related state variables."""
    if "session_id" not in st.session_state:
        st.session_state.session_id = None
    if "session_initialized" not in st.session_state:
        st.session_state.session_initialized = False