# Entrance point
from datetime import datetime
import streamlit as st

from core.profile_io import init_session_state
from core.resume_renderer import render_resume_html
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

st.set_page_config(
    page_title="GeoResume - Smart Resume Builder",
    page_icon="📄",
    layout="centered",
)

init_session_state()

country_code, rules = render_sidebar()
layout_rules = rules.get("layout_rules", {})

st.title("📄 GeoResume Builder")
st.write(
    "Fill out your profile once — the system automatically adapts fields and"
    " document layout to local legal and cultural standards."
)

photo_base64, birth_date, email_valid = render_personal_info_section(
    country_code, rules, layout_rules
)
target_position, expected_salary, employment_types, about_me = (
    render_career_target_section(layout_rules)
)
render_experience_section(country_code, rules)
render_education_section(country_code, rules)
core_skills, interests = render_skills_and_interests_section(layout_rules)
render_certifications_section(country_code)
render_activities_section(country_code)
render_jasoseo_section(layout_rules)

st.divider()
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
        context = {
            "personal_info": {
                "full_name_en": st.session_state.full_name_en,
                "full_name_local": st.session_state.full_name_local,
                "email": st.session_state.email,
                "phone": st.session_state.phone,
                "location": st.session_state.location,
                "birth_date": str(birth_date) if birth_date else None,
                "photo_base64": photo_base64,
            },
            "extra_contacts": st.session_state.extra_contacts,
            "career_target": {
                "position": target_position,
                "expected_salary": expected_salary,
                "employment_types": employment_types,
                "summary": about_me,
            },
            "experience": st.session_state.experience_list,
            "education": st.session_state.education_list,
            "skills": core_skills,
            "interests": interests,
            "current_date": datetime.now().strftime("%Y년 %m월 %d일"),
            "certifications": st.session_state.certifications_list,
            "activities": st.session_state.activities_list,
            "jasoseo": {
                "background": st.session_state.get("jasoseo_background", ""),
                "personality": st.session_state.get("jasoseo_personality", ""),
                "motivation": st.session_state.get("jasoseo_motivation", ""),
                "aspiration": st.session_state.get("jasoseo_aspiration", ""),
                "special_notes": st.session_state.get("jasoseo_special_notes", ""),
            },
        }

        template_file, rendered_html = render_resume_html(country_code, context)
        safe_name = display_name.replace(" ", "_")

        st.session_state.generated_resume = {
            "download_html": rendered_html,
            "template_file": template_file,
            "file_name": f"{safe_name}_Resume_{country_code}.html",
        }

render_preview_section()