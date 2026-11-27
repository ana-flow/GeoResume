from collections.abc import Mapping


def _has_birth_date(profile):
    value = profile.get("birth_date")
    return bool(value.strip()) if isinstance(value, str) else value is not None


def _has_interests(profile):
    value = profile.get("interests")
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, list):
        return any(str(item).strip() for item in value if item is not None)
    return bool(value)


_SUPPORTED_CONDITIONS = {
    "has_birth_date": _has_birth_date,
    "has_interests": _has_interests,
}


def evaluate_profile_warnings(profile, country_rules):
    if not isinstance(profile, Mapping):
        raise ValueError("Profile state must be an object.")
    if not isinstance(country_rules, dict):
        raise ValueError("Country rules must be an object.")

    warnings = country_rules.get("warnings", [])
    if not isinstance(warnings, list):
        raise ValueError("Country rules 'warnings' must be a list.")

    messages = []
    for warning in warnings:
        if not isinstance(warning, dict):
            continue
        condition = warning.get("condition")
        if not isinstance(condition, str):
            continue
        check = _SUPPORTED_CONDITIONS.get(condition)
        if check is not None and check(profile):
            message = warning.get("message")
            if isinstance(message, str) and message.strip():
                messages.append(message)
    return messages