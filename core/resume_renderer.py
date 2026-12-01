# Jinja2 environment, filters (contact-link), render and dark preview
#
import html
import json
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup
from datetime import datetime
from core.rules_loader import get_template_filename

def format_contact_link(val):
    v = (val or "").strip()
    if not v:
        return ""
    safe_text = html.escape(v)

    if "@" in v and "/" not in v and " " not in v:
        href = f"mailto:{v}"
    elif v.startswith(("http://", "https://")):
        href = v
    elif "/" in v and " " not in v and "." in v.split("/", 1)[0]:
        href = f"https://{v}"
    else:
        return safe_text

    if not href.startswith(("https://", "http://", "mailto:")):
        return safe_text

    safe_href = html.escape(href, quote=True)
    target = "" if href.startswith("mailto:") else ' target="_blank" rel="noopener noreferrer"'
    return Markup(f'<a href="{safe_href}"{target}>{safe_text}</a>')

def build_resume_context(
    state,
    photo_base64=None,
    birth_date=None,
    target_position="",
    expected_salary=None,
    employment_types=None,
    about_me=None,
    core_skills="",
    interests=None,
    now=None,
):
    current_dt = now or datetime.now()
    return {
        "personal_info": {
            "full_name_en": state.get("full_name_en", ""),
            "full_name_local": state.get("full_name_local", ""),
            "email": state.get("email", ""),
            "phone": state.get("phone", ""),
            "location": state.get("location", ""),
            "birth_date": str(birth_date) if birth_date else None,
            "photo_base64": photo_base64,
        },
        "extra_contacts": state.get("extra_contacts", []),
        "career_target": {
            "position": target_position,
            "expected_salary": expected_salary,
            "employment_types": employment_types or [],
            "summary": about_me,
        },
        "experience": state.get("experience_list", []),
        "education": state.get("education_list", []),
        "skills": core_skills,
        "interests": interests,
        "current_date": current_dt.strftime("%Y년 %m월 %d일"),
        "certifications": state.get("certifications_list", []),
        "activities": state.get("activities_list", []),
        "jasoseo": {
            "background": state.get("jasoseo_background", ""),
            "personality": state.get("jasoseo_personality", ""),
            "motivation": state.get("jasoseo_motivation", ""),
            "aspiration": state.get("jasoseo_aspiration", ""),
            "special_notes": state.get("jasoseo_special_notes", ""),
        },
    }

def render_resume_html(country_code, context, rules=None):
    env = Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(["html", "xml"]),
    )
    env.filters["contact_link"] = format_contact_link
    template_file = get_template_filename(country_code, rules)
    template = env.get_template(template_file)
    return template_file, template.render(context)

def make_preview_html(html_str):
    dark_css = """
    <style id="georesume-dark-preview">
        body {
            background-color: #1e1f24 !important;
            color: #e6e8eb !important;
        }
        table {
            background-color: #262830 !important;
            color: #e6e8eb !important;
        }
        th {
            background-color: #323540 !important;
            color: #f3f4f6 !important;
        }
        td, th {
            color: #e6e8eb !important;
            border-color: #555a68 !important;
        }
        a {
            color: #93c5fd !important;
        }
        .photo-cell {
            background-color: #2b2d36 !important;
        }
        .header, .section-title {
            border-color: #9ca3af !important;
        }
        .section-heading {
            border-left-color: #93c5fd !important;
        }
        .contact-line, .extra-contact-item {
            color: #cbd5e1 !important;
        }
    </style>
    """

    sync_script = f"""
    <script>
        (function() {{
            const DARK_CSS_TEXT = {json.dumps(dark_css)};

            function isParentDark() {{
                try {{
                    const parentDoc = window.parent.document;
                    let el = parentDoc.querySelector('[data-testid="stAppViewContainer"]') || parentDoc.body;
                    while (el) {{
                        const bg = getComputedStyle(el).backgroundColor;
                        const m = bg.match(/rgba?\\(\\s*(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)(?:\\s*,\\s*([\\d.]+))?\\s*\\)/i);
                        if (m) {{
                            const alpha = m[4] !== undefined ? parseFloat(m[4]) : 1;
                            if (alpha > 0.05) {{
                                const luminance = 0.2126 * Number(m[1]) + 0.7152 * Number(m[2]) + 0.0722 * Number(m[3]);
                                return luminance < 128;
                            }}
                        }}
                        el = el.parentElement;
                    }}
                }} catch (e) {{}}
                return Boolean(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
            }}

            function applyTheme() {{
                const existing = document.getElementById('georesume-dark-preview');
                if (isParentDark()) {{
                    if (!existing) {{
                        const wrapper = document.createElement('div');
                        wrapper.innerHTML = DARK_CSS_TEXT.trim();
                        if (wrapper.firstElementChild) {{
                            document.head.appendChild(wrapper.firstElementChild);
                        }}
                    }}
                }} else if (existing) {{
                    existing.remove();
                }}
            }}

            applyTheme();
            setInterval(applyTheme, 400);
        }})();
    </script>
    """

    if "</head>" in html_str:
        return html_str.replace("</head>", f"{sync_script}\n</head>", 1)
    return sync_script + html_str