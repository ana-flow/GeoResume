# Sidebar: choose country, load/save JSON-profile
import streamlit as st
from core.profile_io import export_profile_json, import_profile_json
from core.rules_loader import load_country_rules
from core.validators import get_safe_name

def render_sidebar():
    st.sidebar.title("🎯 Target Market")

    selected_country = st.sidebar.selectbox(
        "Select target country:",
        options=["United States (US)", "South Korea (KR)"],
    )

    country_code = "US" if "US" in selected_country else "KR"
    rules = load_country_rules(country_code)

    if rules:
        st.sidebar.success(f"Active standard: {rules.get('country_name')}")
    else:
        st.sidebar.error("Rule file not found in 'rules/' directory.")
        st.stop()

    st.sidebar.divider()
    st.sidebar.subheader("💾 Profile Data")

    uploaded_profile = st.sidebar.file_uploader(
        "Load Profile (.json)", type=["json"], key="profile_uploader"
    )
    if uploaded_profile is not None:
        if st.sidebar.button("Apply Loaded Profile", type="primary"):
            try:
                import_profile_json(uploaded_profile)
                st.sidebar.success("Profile loaded!")
                st.rerun()
            except Exception:
                st.sidebar.error("Invalid JSON profile format.")

    st.sidebar.download_button(
        label="⬇️ Save Profile (.json)",
        data=export_profile_json(),
        file_name=f"{get_safe_name()}_Profile_{country_code}.json",
        mime="application/json",
    )

    return country_code, rules