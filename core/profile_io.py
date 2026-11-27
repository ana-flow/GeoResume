# JSON-profile export/import & empty elements factory
import json
import uuid

PROFILE_VERSION = "1.0"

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


def export_profile_json(state):
    payload = serialize_profile_dict(state)
    return json.dumps(payload, ensure_ascii=False, indent=2)

def serialize_profile_dict(state):
    # Кросс-страновой профиль: без локального имени и специфичных полей заявки
    clean_contacts = [
        {"label": str(c.get("label", "")), "value": str(c.get("value", ""))}
        for c in state.get("extra_contacts", [])
        if isinstance(c, dict)
    ]
    clean_experience = [
        {
            "period": str(e.get("period", "")),
            "company": str(e.get("company", "")),
            "role": str(e.get("role", "")),
            "description": str(e.get("description", "")),
        }
        for e in state.get("experience_list", [])
        if isinstance(e, dict)
    ]
    clean_education = [
        {
            "institution": str(ed.get("institution", "")),
            "major": str(ed.get("major", "")),
            "period": str(ed.get("period", "")),
            "gpa": str(ed.get("gpa", "")),
        }
        for ed in state.get("education_list", [])
        if isinstance(ed, dict)
    ]
    clean_certifications = [
        {
            "name": str(c.get("name", "")),
            "issuer": str(c.get("issuer", "")),
            "date": str(c.get("date", "")),
        }
        for c in state.get("certifications_list", [])
        if isinstance(c, dict)
    ]
    clean_activities = [
        {
            "period": str(a.get("period", "")),
            "organization": str(a.get("organization", "")),
            "role": str(a.get("role", "")),
            "description": str(a.get("description", "")),
        }
        for a in state.get("activities_list", [])
        if isinstance(a, dict)
    ]

    emp_types = state.get("employment_types", [])
    if not isinstance(emp_types, list):
        emp_types = []

    return {
        "version": PROFILE_VERSION,
        "full_name_en": str(state.get("full_name_en", "")),
        "email": str(state.get("email", "")),
        "phone": str(state.get("phone", "")),
        "location": str(state.get("location", "")),
        "extra_contacts": clean_contacts,
        "experience": clean_experience,
        "education": clean_education,
        "certifications": clean_certifications,
        "activities": clean_activities,
        "target_position": str(state.get("target_position", "")),
        "expected_salary": str(state.get("expected_salary", "")),
        "employment_types": [str(x) for x in emp_types],
        "about_me": str(state.get("about_me", "")),
        "core_skills": str(state.get("core_skills", "")),
        "interests": str(state.get("interests", "")),
    }

def parse_and_validate_profile(raw_text_or_obj):
    data = json.loads(raw_text_or_obj) if isinstance(raw_text_or_obj, (str, bytes)) else raw_text_or_obj
    if not isinstance(data, dict):
        raise ValueError("Profile JSON must be an object.")

    version = str(data.get("version", PROFILE_VERSION))
    if version != PROFILE_VERSION:
        raise ValueError(f"Unsupported profile version: {version}")

    for list_key in (
        "extra_contacts",
        "experience",
        "education",
        "certifications",
        "activities",
    ):
        if list_key in data and data[list_key] is not None and not isinstance(data[list_key], list):
            raise ValueError(f"Invalid type for '{list_key}'.")
        if isinstance(data.get(list_key), list) and any(
            not isinstance(item, dict) for item in data[list_key]
        ):
            raise ValueError(f"Invalid item type in '{list_key}'.")

    if "employment_types" in data and not isinstance(data["employment_types"], list):
        raise ValueError("Invalid type for 'employment_types'.")
    if any(not isinstance(item, str) for item in data.get("employment_types", [])):
        raise ValueError("Invalid item type in 'employment_types'.")

    return data

def import_profile_json(raw_text_or_obj):
    data = parse_and_validate_profile(raw_text_or_obj)
    emp_types = data.get("employment_types", [])

    return {
        "full_name_en": str(data.get("full_name_en", "")),
        "full_name_local": "",
        "email": str(data.get("email", "")),
        "phone": str(data.get("phone", "")),
        "location": str(data.get("location", "")),
        "birth_date": None,
        "target_position": str(data.get("target_position", "")),
        "expected_salary": str(data.get("expected_salary", "")),
        "employment_types": [str(x) for x in emp_types] if isinstance(emp_types, list) else [],
        "about_me": str(data.get("about_me", "")),
        "core_skills": str(data.get("core_skills", "")),
        "interests": str(data.get("interests", "")),
        "jasoseo_background": "",
        "jasoseo_personality": "",
        "jasoseo_motivation": "",
        "jasoseo_aspiration": "",
        "jasoseo_special_notes": "",
        "_json_resume_custom": {},
        "extra_contacts": [
            {
                "id": str(uuid.uuid4()),
                "label": str(c.get("label", "")) if isinstance(c, dict) else "",
                "value": str(c.get("value", "")) if isinstance(c, dict) else "",
            }
            for c in data.get("extra_contacts") or []
        ] or [new_contact_item()],
        "experience_list": [
            {
                "id": str(uuid.uuid4()),
                "period": str(e.get("period", "")) if isinstance(e, dict) else "",
                "company": str(e.get("company", "")) if isinstance(e, dict) else "",
                "role": str(e.get("role", "")) if isinstance(e, dict) else "",
                "description": str(e.get("description", "")) if isinstance(e, dict) else "",
            }
            for e in data.get("experience") or []
        ] or [new_experience_item()],
        "education_list": [
            {
                "id": str(uuid.uuid4()),
                "institution": str(ed.get("institution", "")) if isinstance(ed, dict) else "",
                "major": str(ed.get("major", "")) if isinstance(ed, dict) else "",
                "period": str(ed.get("period", "")) if isinstance(ed, dict) else "",
                "gpa": str(ed.get("gpa", "")) if isinstance(ed, dict) else "",
            }
            for ed in data.get("education") or []
        ] or [new_education_item()],
        "certifications_list": [
            {
                "id": str(uuid.uuid4()),
                "name": str(c.get("name", "")) if isinstance(c, dict) else "",
                "issuer": str(c.get("issuer", "")) if isinstance(c, dict) else "",
                "date": str(c.get("date", "")) if isinstance(c, dict) else "",
            }
            for c in data.get("certifications") or []
        ] or [new_certification_item()],
        "activities_list": [
            {
                "id": str(uuid.uuid4()),
                "period": str(a.get("period", "")) if isinstance(a, dict) else "",
                "organization": str(a.get("organization", "")) if isinstance(a, dict) else "",
                "role": str(a.get("role", "")) if isinstance(a, dict) else "",
                "description": str(a.get("description", "")) if isinstance(a, dict) else "",
            }
            for a in data.get("activities") or []
        ] or [new_activity_item()],
    }