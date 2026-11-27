# Loads and validates country rules and provides the country catalog.
import json
from pathlib import Path

RULES_DIR = Path(__file__).resolve().parent.parent / "rules"

_REQUIRED_LAYOUT_KEYS = (
    "salary_allowed",
    "employment_type_allowed",
    "interests_allowed",
    "summary_allowed",
    "photo_allowed",
    "birthdate_allowed",
    "jasoseo_allowed",
    "local_name_allowed",
)
_REQUIRED_FORM_TEXT_KEYS = (
    "personal_info_title",
    "full_name_label",
    "local_name_label",
    "location_placeholder",
    "experience_section_title",
    "experience_period_label",
    "experience_period_placeholder",
    "education_section_title",
    "education_period_label",
    "education_period_placeholder",
    "gpa_label",
    "gpa_placeholder",
    "certification_date_placeholder",
    "activity_period_placeholder",
)


def _validate_country_rules(rules, path):
    if not isinstance(rules, dict):
        raise ValueError(f"Country rules in '{path.name}' must be an object.")
    for key in ("country_code", "country_name", "template", "layout_rules", "form_text", "warnings"):
        if key not in rules:
            raise ValueError(f"Missing '{key}' in country rules '{path.name}'.")

    if not isinstance(rules["country_code"], str) or not rules["country_code"].strip():
        raise ValueError(f"Invalid 'country_code' in country rules '{path.name}'.")
    if not isinstance(rules["country_name"], str) or not rules["country_name"].strip():
        raise ValueError(f"Invalid 'country_name' in country rules '{path.name}'.")
    template = rules["template"]
    if (
        not isinstance(template, str)
        or not template.endswith(".html")
        or Path(template).name != template
    ):
        raise ValueError(f"Invalid 'template' in country rules '{path.name}'.")

    layout = rules["layout_rules"]
    if not isinstance(layout, dict):
        raise ValueError(f"Invalid 'layout_rules' in country rules '{path.name}'.")
    for key in _REQUIRED_LAYOUT_KEYS:
        if key not in layout or not isinstance(layout[key], bool):
            raise ValueError(f"Missing or invalid layout setting '{key}' in '{path.name}'.")

    form_text = rules["form_text"]
    if not isinstance(form_text, dict):
        raise ValueError(f"Invalid 'form_text' in country rules '{path.name}'.")
    for key in _REQUIRED_FORM_TEXT_KEYS:
        if key not in form_text or not isinstance(form_text[key], str):
            raise ValueError(f"Missing or invalid form text '{key}' in '{path.name}'.")

    warnings = rules["warnings"]
    if not isinstance(warnings, list):
        raise ValueError(f"Invalid 'warnings' in country rules '{path.name}'.")
    for warning in warnings:
        if (
            not isinstance(warning, dict)
            or not isinstance(warning.get("condition"), str)
            or not warning["condition"].strip()
            or not isinstance(warning.get("message"), str)
            or not warning["message"].strip()
        ):
            raise ValueError(f"Invalid warning entry in country rules '{path.name}'.")
    return rules


def _load_country_file(path):
    try:
        with path.open("r", encoding="utf-8") as rules_file:
            rules = json.load(rules_file)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in country rules '{path.name}'.") from exc
    return _validate_country_rules(rules, path)


def load_country_catalog():
    countries = [_load_country_file(path) for path in sorted(RULES_DIR.glob("*.json"))]
    codes = [country["country_code"].upper() for country in countries]
    if len(codes) != len(set(codes)):
        raise ValueError("Country rule files must have unique country_code values.")
    return sorted(countries, key=lambda country: country["country_name"].casefold())


def load_country_rules(country_code):
    country_code = str(country_code).upper()
    return next(
        (country for country in load_country_catalog() if country["country_code"].upper() == country_code),
        None,
    )


def get_layout_rules(rules):
    if not isinstance(rules, dict):
        return {}
    layout = rules.get("layout_rules")
    return layout if isinstance(layout, dict) else {}


def get_template_filename(country_code, rules=None):
    selected_rules = rules if isinstance(rules, dict) else load_country_rules(country_code)
    if selected_rules is None:
        raise ValueError(f"No country rules found for '{country_code}'.")
    return selected_rules["template"]