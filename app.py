# Entrance point
import base64
from datetime import date, datetime
import json
import re
import uuid
import html
from jinja2 import Environment, FileSystemLoader
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="GeoResume - Smart Resume Builder",
    page_icon="📄",
    layout="centered",
)


def get_safe_name():
    display_name = (
            st.session_state.get("full_name_en", "").strip()
            or st.session_state.get("full_name_local", "").strip()
            or "Resume"
    )
    return re.sub(r"[^\w\-]", "_", display_name)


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
    return f'<a href="{safe_href}"{target}>{safe_text}</a>'


def load_country_rules(country_code):
    file_name = "rules/us.json" if country_code == "US" else "rules/kr.json"
    try:
        with open(file_name, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def is_valid_email(email_str):
    if not email_str:
        return True
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return re.match(pattern, email_str.strip()) is not None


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
        "interests": st.session_state.get("interests", "")
    }
    return json.dumps(profile_data, ensure_ascii=False, indent=2)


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
                                          {"id": str(uuid.uuid4()), "label": c.get("label", ""),
                                           "value": c.get("value", "")}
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


# --- Initialize Session State ---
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

# --- Sidebar: Target Country Selection ---
st.sidebar.title("🎯 Target Market")

selected_country = st.sidebar.selectbox(
    "Select target country:",
    options=["United States (US)", "South Korea (KR)"],
)

country_code = "US" if "US" in selected_country else "KR"
rules = load_country_rules(country_code)

if rules:
    st.sidebar.success(f"Active standard: {rules.get('country_name')}")
else:
    st.sidebar.error("Rule file not found in 'rules/' directory.")
    st.stop()

st.sidebar.divider()
st.sidebar.subheader("💾 Profile Data")

uploaded_profile = st.sidebar.file_uploader(
    "Load Profile (.json)", type=["json"], key="profile_uploader"
)
if uploaded_profile is not None:
    if st.sidebar.button("Apply Loaded Profile", type="primary"):
        try:
            import_profile_json(uploaded_profile)
            st.sidebar.success("Profile loaded!")
            st.rerun()
        except Exception:
            st.sidebar.error("Invalid JSON profile format.")

st.sidebar.download_button(
    label="⬇️ Save Profile (.json)",
    data=export_profile_json(),
    file_name=f"{get_safe_name()}_Profile_{country_code}.json",
    mime="application/json",
)

layout_rules = rules.get("layout_rules", {})

# Main App Header
st.title("📄 GeoResume Builder")
st.write(
    "Fill out your profile once — the system automatically adapts fields and"
    " document layout to local legal and cultural standards."
)

# --- 1. Personal Information ---
section_1_title = (
    "1. Personal Information"
    if country_code == "US"
    else f"1. {rules['sections_config']['personal_info']['korean_header']} (Personal Info)"
)
st.header(section_1_title)

photo_allowed = layout_rules.get("photo_allowed", False)
birthdate_allowed = layout_rules.get("birthdate_allowed", False)

photo_base64 = None
if photo_allowed:
    col1, col2 = st.columns([1, 2])
    with col1:
        uploaded_photo = st.file_uploader(
            "Photo (3x4 cm, formal attire)", type=["jpg", "jpeg", "png"]
        )
        if uploaded_photo is not None:
            photo_base64 = base64.b64encode(uploaded_photo.read()).decode("utf-8")
    with col2:
        st.session_state.full_name_en = st.text_input(
            "Full Name (English)", value=st.session_state.full_name_en
        )
        st.session_state.full_name_local = st.text_input(
            "Full Name (Korean / Local — Optional)",
            value=st.session_state.full_name_local,
            placeholder="Optional if you do not speak Korean",
        )
        st.session_state.email = st.text_input(
            "Primary Email Address",
            value=st.session_state.email,
            placeholder="name@example.com",
        )
        st.session_state.phone = st.text_input(
            "Phone Number", value=st.session_state.phone
        )
else:
    st.session_state.full_name_en = st.text_input(
        "Full Name", value=st.session_state.full_name_en
    )
    st.session_state.email = st.text_input(
        "Primary Email Address",
        value=st.session_state.email,
        placeholder="name@example.com",
    )
    st.session_state.phone = st.text_input(
        "Phone Number", value=st.session_state.phone
    )

# Email validation feedback
email_valid = is_valid_email(st.session_state.email)
if st.session_state.email and not email_valid:
    st.error(
        "Invalid email format. Please use a valid address (e.g., user@domain.com)."
    )

st.session_state.location = st.text_input(
    "Location / Address",
    value=st.session_state.location,
    placeholder="e.g., New York, NY" if country_code == "US" else "e.g., Seoul, South Korea",
)

birth_date = None
if birthdate_allowed:
    birth_date = st.date_input(
        "Date of Birth",
        min_value=date(1950, 1, 1),
        max_value=date.today(),
    )

# Dynamic List: Additional Contacts & Links
st.subheader("Additional Contacts & Links (GitHub, LinkedIn, Secondary Email)")
contact_to_remove = None
for contact in st.session_state.extra_contacts:
    cid = contact["id"]
    c_col1, c_col2, c_col3 = st.columns([2, 3, 1])
    with c_col1:
        contact["label"] = st.text_input(
            "Platform / Type",
            value=contact["label"],
            placeholder="e.g., GitHub",
            key=f"contact_lbl_{cid}",
            label_visibility="collapsed",
        )
    with c_col2:
        contact["value"] = st.text_input(
            "URL or Contact",
            value=contact["value"],
            placeholder="e.g., github.com/username",
            key=f"contact_val_{cid}",
            label_visibility="collapsed",
        )
    with c_col3:
        if len(st.session_state.extra_contacts) > 1:
            if st.button("🗑️", key=f"del_contact_{cid}", help="Remove contact"):
                contact_to_remove = cid

if contact_to_remove is not None:
    st.session_state.extra_contacts = [
        item
        for item in st.session_state.extra_contacts
        if item["id"] != contact_to_remove
    ]
    st.rerun()

if st.button("+ Add Contact / Link"):
    st.session_state.extra_contacts.append(new_contact_item())
    st.rerun()

# --- 2. Target Position & Preferences ---
st.header("2. Career Target & Preferences")
target_position = st.text_input(
    "Desired Position / Job Title",
    placeholder="e.g., Software Engineer, Product Manager",
    key="target_position",
)

expected_salary = None
if layout_rules.get("salary_allowed", False):
    expected_salary = st.text_input(
        "Expected Salary",
        placeholder="e.g., 45,000,000 KRW or Negotiable (회사내규에 따름)",
        key="expected_salary",
    )

employment_types = []
if layout_rules.get("employment_type_allowed", False):
    employment_types = st.multiselect(
        "Preferred Employment Type & Schedule",
        options=[
            "Full-time",
            "Part-time",
            "Flexible schedule",
            "Shift work",
            "On-site / Office",
            "Remote",
            "Hybrid",
            "Internship",
            "Permanent",
            "Contract / Project-based",
        ],
        key="employment_types",
    )

about_me = None
if layout_rules.get("summary_allowed", True):
    about_me = st.text_area(
        "Professional Summary / About Me",
        placeholder="Brief 2-3 sentence overview of your background and career goals...",
        key="about_me",
    )

# --- 3. Work Experience (Dynamic List with Unique-ID Delete) ---
section_3_title = (
    "3. Work Experience"
    if country_code == "US"
    else f"3. {rules['sections_config']['experience_and_activities']['korean_header']} (Experience)"
)
st.header(section_3_title)

exp_to_remove = None
for idx, exp in enumerate(st.session_state.experience_list):
    eid = exp["id"]
    with st.expander(f"Experience #{idx + 1}", expanded=True):
        col_a, col_b = st.columns(2)
        with col_a:
            exp["company"] = st.text_input(
                "Company / Organization", value=exp["company"], key=f"exp_comp_{eid}"
            )
            exp["role"] = st.text_input(
                "Position / Role", value=exp["role"], key=f"exp_role_{eid}"
            )
        with col_b:
            exp["period"] = st.text_input(
                "Period",
                value=exp["period"],
                placeholder="e.g., Jan 2024 - Present" if country_code == "US" else "e.g., 2024.01 - 2026.11",
                key=f"exp_period_{eid}",
            )
        exp["description"] = st.text_area(
            "Key Responsibilities & Achievements",
            value=exp["description"],
            placeholder="Start bullet points with action verbs (e.g., Developed, Led, Reduced...)",
            key=f"exp_desc_{eid}",
        )
        if len(st.session_state.experience_list) > 1:
            if st.button("🗑️ Remove Experience", key=f"del_exp_{eid}"):
                exp_to_remove = eid

if exp_to_remove is not None:
    st.session_state.experience_list = [
        item for item in st.session_state.experience_list if item["id"] != exp_to_remove
    ]
    st.rerun()

if st.button("+ Add Work Experience"):
    st.session_state.experience_list.append(new_experience_item())
    st.rerun()

# --- 4. Education (Dynamic List with Unique-ID Delete) ---
section_4_title = (
    "4. Education"
    if country_code == "US"
    else f"4. {rules['sections_config']['education']['korean_header']} (Education)"
)
st.header(section_4_title)

edu_to_remove = None
for idx, edu in enumerate(st.session_state.education_list):
    uid = edu["id"]
    with st.expander(f"Education #{idx + 1}", expanded=True):
        col_a, col_b = st.columns(2)
        with col_a:
            edu["institution"] = st.text_input(
                "University / Institution",
                value=edu["institution"],
                key=f"edu_inst_{uid}",
            )
            edu["major"] = st.text_input(
                "Degree & Major", value=edu["major"], key=f"edu_major_{uid}"
            )
        with col_b:
            edu["period"] = st.text_input(
                "Study Period",
                value=edu["period"],
                placeholder="e.g., Sep 2022 - Jun 2026" if country_code == "US" else "e.g., 2022.09 - 2026.06",
                key=f"edu_period_{uid}",
            )
            gpa_label = (
                "GPA (Optional — hidden if empty)"
                if country_code == "KR"
                else "GPA (Optional)"
            )
            edu["gpa"] = st.text_input(
                gpa_label,
                value=edu["gpa"],
                placeholder="e.g., 4.1 / 4.5" if country_code == "KR" else "e.g., 3.8 / 4.0",
                key=f"edu_gpa_{uid}",
            )
        if len(st.session_state.education_list) > 1:
            if st.button("🗑️ Remove Education", key=f"del_edu_{uid}"):
                edu_to_remove = uid

if edu_to_remove is not None:
    st.session_state.education_list = [
        item for item in st.session_state.education_list if item["id"] != edu_to_remove
    ]
    st.rerun()

if st.button("+ Add Education"):
    st.session_state.education_list.append(new_education_item())
    st.rerun()

# --- 5. Core Skills & Interests ---
st.header("5. Core Skills & Competencies")
core_skills = st.text_area(
    "Key Skills, Tools, and Languages",
    placeholder="e.g., Project Management, Python, SQL, Financial Analysis, Fluent English, Conversational Korean...",
    key="core_skills",
)

interests = None
if layout_rules.get("interests_allowed", True):
    interests = st.text_input(
        "Interests & Hobbies (Optional)",
        placeholder="e.g., Open-source contributing, Marathon running, Chess",
        key="interests",
    )

# --- 6. Certifications & Licenses (Dynamic List with Unique-ID Delete) ---
st.header("6. Certifications & Licenses")

cert_to_remove = None
for idx, cert in enumerate(st.session_state.certifications_list):
    cid = cert["id"]
    with st.expander(f"Certification / License #{idx + 1}", expanded=True):
        col_c1, col_c2, col_c3 = st.columns([2, 2, 1])
        with col_c1:
            cert["name"] = st.text_input(
                "Certification / License Name",
                value=cert["name"],
                placeholder="e.g., AWS Certified Solutions Architect",
                key=f"cert_name_{cid}",
            )
        with col_c2:
            cert["issuer"] = st.text_input(
                "Issuing Organization",
                value=cert["issuer"],
                placeholder="e.g., Amazon Web Services",
                key=f"cert_issuer_{cid}",
            )
        with col_c3:
            cert["date"] = st.text_input(
                "Date",
                value=cert["date"],
                placeholder="e.g., 2025.05" if country_code == "KR" else "e.g., May 2025",
                key=f"cert_date_{cid}",
            )
        if len(st.session_state.certifications_list) > 1:
            if st.button("🗑️ Remove Certification", key=f"del_cert_{cid}"):
                cert_to_remove = cid

if cert_to_remove is not None:
    st.session_state.certifications_list = [
        item
        for item in st.session_state.certifications_list
        if item["id"] != cert_to_remove
    ]
    st.rerun()

if st.button("+ Add Certification / License"):
    st.session_state.certifications_list.append(new_certification_item())
    st.rerun()

# --- 7. Activities & Volunteering (Dynamic List with Unique-ID Delete) ---
st.header("7. Leadership, Activities & Volunteering")

act_to_remove = None
for idx, act in enumerate(st.session_state.activities_list):
    aid = act["id"]
    with st.expander(f"Activity #{idx + 1}", expanded=True):
        col_a1, col_a2, col_a3 = st.columns(3)
        with col_a1:
            act["organization"] = st.text_input(
                "Organization / Club / Event",
                value=act["organization"],
                key=f"act_org_{aid}",
            )
            act["role"] = st.text_input(
                "Role",
                value=act["role"],
                placeholder="e.g., Volunteer Coordinator, Member",
                key=f"act_role_{aid}",
            )
        with col_a2:
            act["period"] = st.text_input(
                "Period",
                value=act["period"],
                placeholder="e.g., 2023.03 - 2024.08" if country_code == "KR" else "e.g., Mar 2023 - Aug 2024",
                key=f"act_period_{aid}",
            )
        act["description"] = st.text_area(
            "Activity Description",
            value=act["description"],
            placeholder="Brief summary of activities, impact, or volunteering...",
            key=f"act_desc_{aid}",
        )
        if len(st.session_state.activities_list) > 1:
            if st.button("🗑️ Remove Activity", key=f"del_act_{aid}"):
                act_to_remove = aid

if act_to_remove is not None:
    st.session_state.activities_list = [
        item
        for item in st.session_state.activities_list
        if item["id"] != act_to_remove
    ]
    st.rerun()

if st.button("+ Add Activity / Volunteering"):
    st.session_state.activities_list.append(new_activity_item())
    st.rerun()

# --- 8. Self-Introduction / 자기소개서 (KR Second Page) ---
if layout_rules.get("jasoseo_allowed", False):
    st.header("8. Self-Introduction / 자기소개서 (Cover Letter Essay)")
    st.caption(
        "Optional: if filled, it will be appended as a second page in Korean"
        " resume format."
    )
    st.text_area(
        "성장과정 (Background & Upbringing)",
        key="jasoseo_background",
        placeholder="Upbringing, formative experiences, and values...",
    )
    st.text_area(
        "성격소개 (Personality & Strengths)",
        key="jasoseo_personality",
        placeholder="Strengths, work style, and areas of growth...",
    )
    st.text_area(
        "지원동기 (Motivation for Applying)",
        key="jasoseo_motivation",
        placeholder="Why this role, industry, or company...",
    )
    st.text_area(
        "희망업무 및 포부 (Target Role & Future Goals)",
        key="jasoseo_aspiration",
        placeholder="What you want to achieve and how you plan to contribute...",
    )
    st.text_area(
        "특기사항 (Special Skills & Notes)",
        key="jasoseo_special_notes",
        placeholder="Additional notable strengths or context...",
    )

# --- Generate & Persist Resume in Session State ---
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
        env = Environment(loader=FileSystemLoader("templates"))
        env.filters["contact_link"] = format_contact_link
        template_file = ("us_template.html" if country_code == "US" else "kr_template.html")
        template = env.get_template(template_file)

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
            }
        }

        rendered_html = template.render(context)
        safe_name = display_name.replace(" ", "_")

        st.session_state.generated_resume = {
            "download_html": rendered_html,
            "template_file": template_file,
            "file_name": f"{safe_name}_Resume_{country_code}.html",
        }

# --- Display Generated Resume Immediately & Persist Across Edits ---
if st.session_state.generated_resume is not None:
    gen = st.session_state.generated_resume
    st.success(f"Resume generated using {gen['template_file']}!")

    st.download_button(
        label="⬇️ Download Resume (HTML / Print to PDF)",
        data=gen["download_html"],
        file_name=gen["file_name"],
        mime="text/html",
    )

    st.subheader("Live Document Preview")
    current_preview = make_preview_html(gen["download_html"])
    components.html(current_preview, height=850, scrolling=True)
