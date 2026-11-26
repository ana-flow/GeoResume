# Loads country rules, helpers for layout_rules
import json

def load_country_rules(country_code):
    file_name = "rules/us.json" if country_code == "US" else "rules/kr.json"
    try:
        with open(file_name, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None