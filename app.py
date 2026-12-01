# Entrance point
import streamlit as st
from core.profile_io import (
    new_activity_item,
    new_certification_item,
    new_contact_item,
    new_education_item,
    new_experience_item,
)
from core.profile_warnings import evaluate_profile_warnings
from core.resume_renderer import build_resume_context, render_resume_html
from core.rules_loader import get_layout_rules
from core.validators import build_safe_name
from ui.preview import render_preview_section
from ui.sections import (
    render_activities_section,
    render_career_target_section,
    render_certifications_section,
    render_education_section,
    render_experience_section,
    render_jasoseo_section,
    render_personal_info_section,
    render_skills_and_interests_section,
)
from ui.sidebar import render_sidebar


def init_session_state():
    defaults = {
        "full_name_en": "",
        "full_name_local": "",
        "email": "",
        "phone": "",
        "location": "",
        "extra_contacts": None,
        "education_list": None,
        "experience_list": None,
        "generated_resume": None,
        "certifications_list": None,
        "activities_list": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    if st.session_state.extra_contacts is None:
        st.session_state.extra_contacts = [new_contact_item()]
    if st.session_state.education_list is None:
        st.session_state.education_list = [new_education_item()]
    if st.session_state.experience_list is None:
        st.session_state.experience_list = [new_experience_item()]
    if st.session_state.certifications_list is None:
        st.session_state.certifications_list = [new_certification_item()]
    if st.session_state.activities_list is None:
        st.session_state.activities_list = [new_activity_item()]


st.set_page_config(
    page_title="GeoResume - Smart Resume Builder",
    page_icon="📃",
    layout="centered",
)

init_session_state()

country_code, rules = render_sidebar()
layout_rules = get_layout_rules(rules)

st.title("📃 GeoResume Builder")
st.write(
    "Fill out your profile once — the system automatically adapts fields and"
    " document layout to local legal and cultural standards."
)

photo_base64, birth_date, email_valid = render_personal_info_section(
    rules, layout_rules
)
target_position, expected_salary, employment_types, about_me = (
    render_career_target_section(layout_rules)
)
render_experience_section(rules)
render_education_section(rules)
core_skills, interests = render_skills_and_interests_section(layout_rules)
render_certifications_section(rules)
render_activities_section(rules)
render_jasoseo_section(layout_rules)

st.divider()
for warning in evaluate_profile_warnings(st.session_state, rules):
    st.info(f"⚠️ {warning}")

if st.button("Generate Resume", type="primary"):
    display_name = (
        st.session_state.full_name_en.strip()
        or st.session_state.full_name_local.strip()
    )
    if not email_valid:
        st.error("Please fix the email format before generating your resume.")
    elif not display_name:
        st.warning("Please enter your Full Name to generate the resume.")
    else:
        context = build_resume_context(
            st.session_state,
            photo_base64=photo_base64,
            birth_date=birth_date,
            target_position=target_position,
            expected_salary=expected_salary,
            employment_types=employment_types,
            about_me=about_me,
            core_skills=core_skills,
            interests=interests,
        )
        template_file, rendered_html = render_resume_html(country_code, context, rules)
        safe_name = build_safe_name(
            st.session_state.full_name_en, st.session_state.full_name_local
        )

        st.session_state.generated_resume = {
            "download_html": rendered_html,
            "template_file": template_file,
            "file_name": f"{safe_name}_Resume_{country_code}.html",
        }

render_preview_section()