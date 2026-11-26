# Validation (email, etc.) and cleanup
import re
import streamlit as st

def get_safe_name():
    display_name = (
        st.session_state.get("full_name_en", "").strip()
        or st.session_state.get("full_name_local", "").strip()
        or "Resume"
    )
    return re.sub(r"[^\w\-]", "_", display_name)


def is_valid_email(email_str):
    if not email_str:
        return True
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return re.match(pattern, email_str.strip()) is not None