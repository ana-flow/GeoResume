# JSON-profile export/import & empty elements factory
import json
import uuid
import streamlit as st

def new_contact_item():
    return {"id": str(uuid.uuid4()), "label": "", "value": ""}


def new_certification_item():
    return {"id": str(uuid.uuid4()), "name": "", "issuer": "", "date": ""}


def new_activity_item():
    return {
        "id": str(uuid.uuid4()),
        "period": "",
        "organization": "",
        "role": "",
        "description": "",
    }


def new_education_item():
    return {
        "id": str(uuid.uuid4()),
        "institution": "",
        "major": "",
        "period": "",
        "gpa": "",
    }


def new_experience_item():
    return {
        "id": str(uuid.uuid4()),
        "period": "",
        "company": "",
        "role": "",
        "description": "",
    }


def init_session_state():
    if "full_name_en" not in st.session_state:
        st.session_state.full_name_en = ""
    if "full_name_local" not in st.session_state:
        st.session_state.full_name_local = ""
    if "email" not in st.session_state:
        st.session_state.email = ""
    if "phone" not in st.session_state:
        st.session_state.phone = ""
    if "location" not in st.session_state:
        st.session_state.location = ""

    if "extra_contacts" not in st.session_state:
        st.session_state.extra_contacts = [new_contact_item()]

    if "education_list" not in st.session_state:
        st.session_state.education_list = [new_education_item()]

    if "experience_list" not in st.session_state:
        st.session_state.experience_list = [new_experience_item()]

    if "generated_resume" not in st.session_state:
        st.session_state.generated_resume = None

    if "certifications_list" not in st.session_state:
        st.session_state.certifications_list = [new_certification_item()]

    if "activities_list" not in st.session_state:
        st.session_state.activities_list = [new_activity_item()]


def export_profile_json():
    # Сохраняем только кросс-страновые поля (без локального имени для конкретной страны)
    clean_contacts = [
        {"label": c["label"], "value": c["value"]}
        for c in st.session_state.extra_contacts
    ]
    clean_experience = [
        {
            "period": e["period"],
            "company": e["company"],
            "role": e["role"],
            "description": e["description"],
        }
        for e in st.session_state.experience_list
    ]
    clean_education = [
        {
            "institution": ed["institution"],
            "major": ed["major"],
            "period": ed["period"],
            "gpa": ed["gpa"],
        }
        for ed in st.session_state.education_list
    ]
    clean_certifications = [
        {"name": c["name"], "issuer": c["issuer"], "date": c["date"]}
        for c in st.session_state.certifications_list
    ]
    clean_activities = [
        {
            "period": a["period"],
            "organization": a["organization"],
            "role": a["role"],
            "description": a["description"],
        }
        for a in st.session_state.activities_list
    ]
    profile_data = {
        "version": "1.0",
        "full_name_en": st.session_state.full_name_en,
        "email": st.session_state.email,
        "phone": st.session_state.phone,
        "location": st.session_state.location,
        "extra_contacts": clean_contacts,
        "experience": clean_experience,
        "education": clean_education,
        "certifications": clean_certifications,
        "activities": clean_activities,
        "target_position": st.session_state.get("target_position", ""),
        "expected_salary": st.session_state.get("expected_salary", ""),
        "employment_types": st.session_state.get("employment_types", []),
        "about_me": st.session_state.get("about_me", ""),
        "core_skills": st.session_state.get("core_skills", ""),
        "interests": st.session_state.get("interests", ""),
    }
    return json.dumps(profile_data, ensure_ascii=False, indent=2)


def import_profile_json(uploaded_file):
    data = json.load(uploaded_file)
    st.session_state.full_name_en = data.get("full_name_en", "")
    st.session_state.email = data.get("email", "")
    st.session_state.phone = data.get("phone", "")
    st.session_state.location = data.get("location", "")

    st.session_state.target_position = data.get("target_position", "")
    st.session_state.expected_salary = data.get("expected_salary", "")
    st.session_state.employment_types = data.get("employment_types", [])
    st.session_state.about_me = data.get("about_me", "")
    st.session_state.core_skills = data.get("core_skills", "")
    st.session_state.interests = data.get("interests", "")

    contacts = data.get("extra_contacts", [])
    st.session_state.extra_contacts = [
        {
            "id": str(uuid.uuid4()),
            "label": c.get("label", ""),
            "value": c.get("value", ""),
        }
        for c in contacts
    ] or [new_contact_item()]

    experiences = data.get("experience", [])
    st.session_state.experience_list = [
        {
            "id": str(uuid.uuid4()),
            "period": e.get("period", ""),
            "company": e.get("company", ""),
            "role": e.get("role", ""),
            "description": e.get("description", ""),
        }
        for e in experiences
    ] or [new_experience_item()]

    educations = data.get("education", [])
    st.session_state.education_list = [
        {
            "id": str(uuid.uuid4()),
            "institution": ed.get("institution", ""),
            "major": ed.get("major", ""),
            "period": ed.get("period", ""),
            "gpa": ed.get("gpa", ""),
        }
        for ed in educations
    ] or [new_education_item()]

    certifications = data.get("certifications", [])
    st.session_state.certifications_list = [
        {
            "id": str(uuid.uuid4()),
            "name": c.get("name", ""),
            "issuer": c.get("issuer", ""),
            "date": c.get("date", ""),
        }
        for c in certifications
    ] or [new_certification_item()]

    activities = data.get("activities", [])
    st.session_state.activities_list = [
        {
            "id": str(uuid.uuid4()),
            "period": a.get("period", ""),
            "organization": a.get("organization", ""),
            "role": a.get("role", ""),
            "description": a.get("description", ""),
        }
        for a in activities
    ] or [new_activity_item()]