import os
import streamlit as st
from datetime import datetime

from backend.constants import CLASS_NAMES
from backend.reports import export_to_csv


def load_css():
    """Inject the external CSS stylesheet into the Streamlit page."""
    css_path = os.path.join(os.path.dirname(__file__), "style.css")
    try:
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass


def render_header():
    """Render the animated gradient page header."""
    st.markdown(
        """
        <div style='text-align: center; padding: 1rem 0;'>
            <h1 style='font-size: 3.5rem; margin: 0; background: linear-gradient(90deg, #00d4ff 0%, #06ffa5 100%);
                -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>
                🌿 Eco-Guard AI
            </h1>
            <p style='font-size: 1.3rem; color: #00d4ff; margin: 0.5rem 0;'>
                Professional Plant Disease Diagnosis &amp; Analysis Platform
            </p>
            <p style='font-size: 1rem; color: #b8c1ec;'>
                Powered by Advanced Deep Learning &bull; Real-time Detection &bull; Expert Recommendations
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")



def render_footer():
    """Render the page footer."""
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; padding: 2rem 0; color: #707ba0;'>
            <p style='margin: 0;'>🌿 <strong>Eco-Guard AI</strong> | Professional Plant Disease Analysis Platform</p>
            <p style='margin: 0.5rem 0 0 0; font-size: 0.9rem;'>
                Powered by TensorFlow &amp; Advanced Deep Learning | &copy; 2024 All Rights Reserved
            </p>
            <p style='margin: 0.5rem 0 0 0; font-size: 0.8rem;'>
                For support: support@ecoguard-ai.com | +1 (555) 123-4567
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
