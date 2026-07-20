import streamlit as st
import requests
import json
import os
from datetime import datetime

# Import components
from ui.components.chat import display_chat_interface
from ui.components.session import initialize_session_state, display_session_management
from ui.components.visualizations import display_visualization_placeholder

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

def main():
    st.set_page_config(
        page_title="UP Police Data Analyst Agent",
        page_icon="👮‍♂️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    initialize_session_state()
    
    # Sidebar
    with st.sidebar:
        st.title("UP Police Data Analyst")
        st.caption("Phase 1: FIR Query Agent")
        display_session_info()
        
        # Connection status
        st.subheader("Connection Status")
        try:
            response = requests.get(f"{API_BASE_URL}/health", timeout=2)
            if response.status_code == 200:
                st.success("✅ Backend Connected")
            else:
                st.error("❌ Backend Disconnected")
        except:
            st.error("❌ Backend Disconnected")
        
        # Export button (placeholder for Phase 2)
        st.subheader("Export")
        if st.button("Export Report", disabled=True):
            st.info("Export functionality coming in Phase 2")
    
    # Main chat interface
    display_chat_interface()
    
    # Visualization placeholder
    display_visualization_placeholder()

if __name__ == "__main__":
    main()