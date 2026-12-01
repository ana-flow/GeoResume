import copy
import json
import re
from collections.abc import Mapping
from datetime import date, datetime
from core.profile_io import (
    new_activity_item,
    new_certification_item,
    new_contact_item,
    new_education_item,
    new_experience_item,
)

_TEXT_FIELDS = (
    "jasoseo_background",
    "jasoseo_personality",
    "jasoseo_motivation",
    "jasoseo_aspiration",
    "jasoseo_special_notes",
)
_PERIOD_FIELDS = {
    "experience_list": "work",
    "education_list": "education",
    "activities_list": "volunteer",
}
_MAPPED_ROOT_FIELDS = {
    "basics",
    "work",
    "education",
    "skills",
    "certificates",
    "volunteer",
    "interests",
    "custom",
}
_MAPPED_BASICS_FIELDS = {
    "name",
    "label",
    "email",
    "phone",
    "summary",
    "location",
    "profiles",
}


def _parse_document(raw_text_or_obj):
    data = json.loads(raw_text_or_obj) if isinstance(raw_text_or_obj, (str, bytes)) else raw_text_or_obj
    if not isinstance(data, dict):
        raise ValueError("JSON Resume must be an object.")
    return data


def _object(data, key):
    value = data.get(key, {})
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError(f"Invalid type for '{key}'.")
    return value


def _array(data, key):
    value = data.get(key, [])
    if value is None:
        raise ValueError(f"Invalid type for '{key}'.")
    if not isinstance(value, list):
        raise ValueError(f"Invalid type for '{key}'.")
    if any(not isinstance(item, dict) for item in value):
        raise ValueError(f"Invalid item type in '{key}'.")
    return value


def _text(value, field):
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"Invalid type for '{field}'.")
    return value


def _text_list(value, field):
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ValueError(f"Invalid type for '{field}'.")
    return value


def _period(start, end):
    return " - ".join(part for part in (start, end) if part)


def _date_for_json_resume(value):
    value = value.strip()
    if not value:
        return ""
    if re.fullmatch(r"\d{4}(?:[-.]\d{1,2})?(?:[-.]\d{1,2})?", value):
        parts = re.split(r"[-.]", value)
        year = int(parts[0])
        if year < 1:
            return ""
        if len(parts) > 1 and not 1 <= int(parts[1]) <= 12:
            return ""
        if len(parts) > 2:
            try:
                date(year, int(parts[1]), int(parts[2]))
            except ValueError:
                return ""
        return "-".join([parts[0], *(part.zfill(2) for part in parts[1:])])
    for pattern in ("%b %Y", "%B %Y"):
        try:
            return datetime.strptime(value, pattern).strftime("%Y-%m")
        except ValueError:
            pass
    return ""


def _period_to_dates(value):
    parts = re.split(r"\s+(?:-|–|—|to)\s+", value.strip(), maxsplit=1, flags=re.IGNORECASE)
    if len(parts) == 1:
        start, end = parts[0], ""
    else:
        start, end = parts
    start_date = _date_for_json_resume(start)
    end_date = end if end.strip().lower() in ("present", "current") else _date_for_json_resume(end)
    return start_date, end_date


def _read_period(item, extension_periods, index):
    if index < len(extension_periods) and extension_periods[index] is not None:
        return _text(extension_periods[index], "custom.georesume.periods")
    return _period(
        _text(item.get("startDate"), "startDate"),
        _text(item.get("endDate"), "endDate"),
    )


def _read_description(item, field):
    summary = _text(item.get("summary"), f"{field}.summary")
    highlights = _text_list(item.get("highlights", []), f"{field}.highlights")
    return "\n".join(part for part in (summary, *highlights) if part)


def _read_custom_extension(data):
    custom = _object(data, "custom")
    extension = _object(custom, "georesume")
    return custom, extension


def _read_json_resume_passthrough(data, basics, extension):
    passthrough = extension.get("json_resume_passthrough")
    if passthrough is None:
        passthrough = {
            "root": {
                key: copy.deepcopy(value)
                for key, value in data.items()
                if key not in _MAPPED_ROOT_FIELDS
            },
            "basics": {
                key: copy.deepcopy(value)
                for key, value in basics.items()
                if key not in _MAPPED_BASICS_FIELDS
            },
        }
    if not isinstance(passthrough, dict):
        raise ValueError("Invalid type for 'custom.georesume.json_resume_passthrough'.")
    root = passthrough.get("root", {})
    basics_fields = passthrough.get("basics", {})
    if not isinstance(root, dict) or not isinstance(basics_fields, dict):
        raise ValueError("Invalid type for 'custom.georesume.json_resume_passthrough'.")
    return copy.deepcopy({"root": root, "basics": basics_fields})

# Reads s standard document `JSON Resume` and transforms it into a GeoResume state structure
def import_json_resume(raw_text_or_obj):
    data = _parse_document(raw_text_or_obj)
    basics = _object(data, "basics")
    custom, extension = _read_custom_extension(data)
    json_resume_passthrough = _read_json_resume_passthrough(data, basics, extension)

    location = _object(basics, "location")
    location_parts = [
        _text(location.get(key), f"basics.location.{key}")
        for key in ("address", "postalCode", "city", "region")
    ]
    location_parts.append(
        _text(location.get("countryName") or location.get("countryCode"), "basics.location.country")
    )
    location_text = ", ".join(part for part in location_parts if part)

    profiles = _array(basics, "profiles")
    profile_contacts = []
    for profile in profiles:
        label = _text(profile.get("network"), "basics.profiles.network")
        value = _text(profile.get("url"), "basics.profiles.url") or _text(
            profile.get("username"), "basics.profiles.username"
        )
        if label or value:
            profile_contacts.append({"label": label, "value": value})

    contacts = extension.get("extra_contacts", profile_contacts)
    if not isinstance(contacts, list) or any(not isinstance(item, dict) for item in contacts):
        raise ValueError("Invalid type for 'custom.georesume.extra_contacts'.")
    extra_contacts = [
        {
            "id": str(item.get("id") or new_contact_item()["id"]),
            "label": _text(item.get("label"), "custom.georesume.extra_contacts.label"),
            "value": _text(item.get("value"), "custom.georesume.extra_contacts.value"),
        }
        for item in contacts
    ] or [new_contact_item()]

    periods = _object(extension, "periods")
    period_lists = {
        key: _text_list(periods.get(name, []), f"custom.georesume.periods.{name}")
        for key, name in _PERIOD_FIELDS.items()
    }

    work = _array(data, "work")
    education = _array(data, "education")
    certificates = _array(data, "certificates")
    volunteer = _array(data, "volunteer")
    skills = _array(data, "skills")
    interests = _array(data, "interests")

    imported_skills = []
    for skill in skills:
        name = _text(skill.get("name"), "skills.name")
        keywords = _text_list(skill.get("keywords", []), "skills.keywords")
        imported_skills.extend(part for part in (name, *keywords) if part)

    imported_interests = []
    for interest in interests:
        name = _text(interest.get("name"), "interests.name")
        keywords = _text_list(interest.get("keywords", []), "interests.keywords")
        imported_interests.extend(part for part in (name, *keywords) if part)

    extension_skills = extension.get("core_skills")
    extension_interests = extension.get("interests")
    if extension_skills is not None:
        extension_skills = _text(extension_skills, "custom.georesume.core_skills")
    if extension_interests is not None:
        extension_interests = _text(extension_interests, "custom.georesume.interests")

    expected_salary = _text(extension.get("expected_salary"), "custom.georesume.expected_salary")
    employment_types = _text_list(
        extension.get("employment_types", []), "custom.georesume.employment_types"
    )
    jasoseo = _object(extension, "jasoseo")
    birth_date = extension.get("birth_date")
    if birth_date:
        birth_date = _text(birth_date, "custom.georesume.birth_date")
        try:
            birth_date = date.fromisoformat(birth_date)
        except ValueError as exc:
            raise ValueError("Invalid date for 'custom.georesume.birth_date'.") from exc
    else:
        birth_date = None

    state = {
        "full_name_en": _text(basics.get("name"), "basics.name"),
        "full_name_local": _text(extension.get("full_name_local"), "custom.georesume.full_name_local"),
        "email": _text(basics.get("email"), "basics.email"),
        "phone": _text(basics.get("phone"), "basics.phone"),
        "location": location_text,
        "birth_date": birth_date,
        "target_position": _text(basics.get("label"), "basics.label"),
        "expected_salary": expected_salary,
        "employment_types": employment_types,
        "about_me": _text(basics.get("summary"), "basics.summary"),
        "core_skills": extension_skills if extension_skills is not None else ", ".join(imported_skills),
        "interests": extension_interests if extension_interests is not None else ", ".join(imported_interests),
        "extra_contacts": extra_contacts,
        "experience_list": [
            {
                "id": new_experience_item()["id"],
                "period": _read_period(item, period_lists["experience_list"], index),
                "company": _text(item.get("name"), "work.name"),
                "role": _text(item.get("position"), "work.position"),
                "description": _read_description(item, "work"),
            }
            for index, item in enumerate(work)
        ] or [new_experience_item()],
        "education_list": [
            {
                "id": new_education_item()["id"],
                "period": _read_period(item, period_lists["education_list"], index),
                "institution": _text(item.get("institution"), "education.institution"),
                "major": ", ".join(
                    part
                    for part in (
                        _text(item.get("studyType"), "education.studyType"),
                        _text(item.get("area"), "education.area"),
                    )
                    if part
                ),
                "gpa": _text(item.get("score"), "education.score"),
            }
            for index, item in enumerate(education)
        ] or [new_education_item()],
        "certifications_list": [
            {
                "id": new_certification_item()["id"],
                "name": _text(item.get("name"), "certificates.name"),
                "issuer": _text(item.get("issuer"), "certificates.issuer"),
                "date": _text(item.get("date"), "certificates.date"),
            }
            for item in certificates
        ] or [new_certification_item()],
        "activities_list": [
            {
                "id": new_activity_item()["id"],
                "period": _read_period(item, period_lists["activities_list"], index),
                "organization": _text(item.get("organization"), "volunteer.organization"),
                "role": _text(item.get("position"), "volunteer.position"),
                "description": _read_description(item, "volunteer"),
            }
            for index, item in enumerate(volunteer)
        ] or [new_activity_item()],
        "_json_resume_custom": copy.deepcopy(custom),
        "_json_resume_passthrough": json_resume_passthrough,
    }
    state["jasoseo_background"] = _text(jasoseo.get("background"), "custom.georesume.jasoseo.background")
    state["jasoseo_personality"] = _text(jasoseo.get("personality"), "custom.georesume.jasoseo.personality")
    state["jasoseo_motivation"] = _text(jasoseo.get("motivation"), "custom.georesume.jasoseo.motivation")
    state["jasoseo_aspiration"] = _text(jasoseo.get("aspiration"), "custom.georesume.jasoseo.aspiration")
    state["jasoseo_special_notes"] = _text(jasoseo.get("special_notes"), "custom.georesume.jasoseo.special_notes")
    return state


def _state_text(state, key):
    return _text(state.get(key), key)


def _state_items(state, key):
    value = state.get(key, [])
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise ValueError(f"Invalid type for '{key}'.")
    return value


def _period_fields(value):
    start, end = _period_to_dates(_text(value, "period"))
    result = {}
    if start:
        result["startDate"] = start
    if end:
        result["endDate"] = end
    return result


def _description_fields(value):
    description = _text(value, "description")
    return {"summary": description} if description else {}


def _date_string(value):
    if value is None or value == "":
        return ""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    value = _text(value, "birth_date")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as exc:
        raise ValueError("Invalid date for 'birth_date'.") from exc


def serialize_json_resume(state):
    if not isinstance(state, Mapping):
        raise ValueError("Profile state must be an object.")

    work = _state_items(state, "experience_list")
    education = _state_items(state, "education_list")
    certificates = _state_items(state, "certifications_list")
    volunteer = _state_items(state, "activities_list")
    contacts = _state_items(state, "extra_contacts")
    employment_types = state.get("employment_types", [])
    if employment_types is None:
        employment_types = []
    if not isinstance(employment_types, list) or any(not isinstance(item, str) for item in employment_types):
        raise ValueError("Invalid type for 'employment_types'.")

    basics = {
        "name": _state_text(state, "full_name_en"),
        "label": _state_text(state, "target_position"),
        "email": _state_text(state, "email"),
        "phone": _state_text(state, "phone"),
        "summary": _state_text(state, "about_me"),
        "profiles": [
            {
                "network": _text(item.get("label"), "extra_contacts.label"),
                "url": _text(item.get("value"), "extra_contacts.value"),
            }
            for item in contacts
            if item.get("label") or item.get("value")
        ],
    }
    location = _state_text(state, "location")
    if location:
        basics["location"] = {"address": location}

    passthrough = state.get("_json_resume_passthrough", {})
    if not isinstance(passthrough, dict):
        raise ValueError("Invalid type for '_json_resume_passthrough'.")
    passthrough_root = passthrough.get("root", {})
    passthrough_basics = passthrough.get("basics", {})
    if not isinstance(passthrough_root, dict) or not isinstance(passthrough_basics, dict):
        raise ValueError("Invalid type for '_json_resume_passthrough'.")
    basics = {**copy.deepcopy(passthrough_basics), **basics}

    skills_text = _state_text(state, "core_skills")
    skills = [
        {"name": item.strip()}
        for item in re.split(r"[,;\n]+", skills_text)
        if item.strip()
    ]
    interests_text = _state_text(state, "interests")
    interests = [
        {"name": item.strip()}
        for item in re.split(r"[,;\n]+", interests_text)
        if item.strip()
    ]

    json_resume = {
        **copy.deepcopy(passthrough_root),
        "basics": basics,
        "work": [
            {
                "name": _text(item.get("company"), "experience_list.company"),
                "position": _text(item.get("role"), "experience_list.role"),
                **_period_fields(item.get("period", "")),
                **_description_fields(item.get("description", "")),
            }
            for item in work
        ],
        "education": [
            {
                "institution": _text(item.get("institution"), "education_list.institution"),
                "area": _text(item.get("major"), "education_list.major"),
                "score": _text(item.get("gpa"), "education_list.gpa"),
                **_period_fields(item.get("period", "")),
            }
            for item in education
        ],
        "skills": skills,
        "certificates": [
            {
                "name": _text(item.get("name"), "certifications_list.name"),
                "issuer": _text(item.get("issuer"), "certifications_list.issuer"),
                "date": _text(item.get("date"), "certifications_list.date"),
            }
            for item in certificates
        ],
        "volunteer": [
            {
                "organization": _text(item.get("organization"), "activities_list.organization"),
                "position": _text(item.get("role"), "activities_list.role"),
                **_period_fields(item.get("period", "")),
                **_description_fields(item.get("description", "")),
            }
            for item in volunteer
        ],
        "interests": interests,
    }

    custom = state.get("_json_resume_custom", {})
    if not isinstance(custom, dict):
        raise ValueError("Invalid type for '_json_resume_custom'.")
    custom = copy.deepcopy(custom)
    extension = custom.get("georesume", {})
    if not isinstance(extension, dict):
        raise ValueError("Invalid type for 'custom.georesume'.")
    extension.update(
        {
            "schema_version": "1.0",
            "full_name_local": _state_text(state, "full_name_local"),
            "birth_date": _date_string(state.get("birth_date")),
            "expected_salary": _state_text(state, "expected_salary"),
            "employment_types": list(employment_types),
            "jasoseo": {key[len("jasoseo_"):]: _state_text(state, key) for key in _TEXT_FIELDS},
            "extra_contacts": [
                {
                    "label": _text(item.get("label"), "extra_contacts.label"),
                    "value": _text(item.get("value"), "extra_contacts.value"),
                }
                for item in contacts
            ],
            "core_skills": skills_text,
            "interests": interests_text,
            "periods": {
                name: [_text(item.get("period"), f"{key}.period") for item in items]
                for key, name in _PERIOD_FIELDS.items()
                for items in [_state_items(state, key)]
            },
            "json_resume_passthrough": {
                "root": copy.deepcopy(passthrough_root),
                "basics": copy.deepcopy(passthrough_basics),
            },
        }
    )
    custom["georesume"] = extension
    json_resume["custom"] = custom
    return json_resume


def export_json_resume(state):
    return json.dumps(serialize_json_resume(state), ensure_ascii=False, indent=2)