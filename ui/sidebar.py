# Sidebar: choose country, load/save JSON-profile
import json
import streamlit as st
from core.json_resume import export_json_resume, import_json_resume
from core.profile_io import import_profile_json
from core.rules_loader import load_country_catalog
from core.validators import build_safe_name

def render_sidebar():
    st.sidebar.title("🎯 Target Market")

    catalog = load_country_catalog()
    if not catalog:
        st.sidebar.error("No country rule files found in 'rules/' directory.")
        st.stop()
    countries = {
        f"{country['country_name']} ({country['country_code']})": country
        for country in catalog
    }
    selected_country = st.sidebar.selectbox(
        "Select target country:",
        options=list(countries),
    )
    rules = countries[selected_country]
    country_code = rules["country_code"]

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
                uploaded_data = json.loads(uploaded_profile.getvalue())
                if isinstance(uploaded_data, dict) and "version" in uploaded_data:
                    profile_state = import_profile_json(uploaded_data)
                else:
                    profile_state = import_json_resume(uploaded_data)
                for key, value in profile_state.items():
                    st.session_state[key] = value
                st.session_state.generated_resume = None
                st.sidebar.success("Profile loaded!")
                st.rerun()
            except Exception:
                st.sidebar.error("Invalid JSON profile format.")

    st.sidebar.download_button(
        label="⬇️ Save JSON Resume (.json)",
        data=export_json_resume(st.session_state),
        file_name=f"{build_safe_name(st.session_state.get('full_name_en'), st.session_state.get('full_name_local'))}_Profile_{country_code}.json",
        mime="application/json",
    )

    return country_code, rules