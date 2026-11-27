# Validation (email, etc.) and cleanup
import re

def build_safe_name(full_name_en="", full_name_local="", fallback="Resume"):
    display_name = (full_name_en or "").strip() or (full_name_local or "").strip() or fallback
    return re.sub(r"[^\w\-]", "_", display_name)

def is_valid_email(email_str):
    if not email_str:
        return True
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return re.match(pattern, email_str.strip()) is not None