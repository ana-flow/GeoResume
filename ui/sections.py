# User ui-interface input fields; these functions collect the User's data,
# and the data then goes into _sections.html (resume file)
import base64
from datetime import date
import streamlit as st
from core.profile_io import (
    new_activity_item,
    new_certification_item,
    new_contact_item,
    new_education_item,
    new_experience_item,
)
from core.validators import is_valid_email


def render_personal_info_section(rules, layout_rules):
    form_text = rules["form_text"]
    st.header(f"1. {form_text['personal_info_title']}")

    photo_allowed = layout_rules.get("photo_allowed", False)
    birthdate_allowed = layout_rules.get("birthdate_allowed", False)
    local_name_allowed = layout_rules.get("local_name_allowed", False)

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
                form_text["full_name_label"], value=st.session_state.full_name_en
            )
            if local_name_allowed:
                st.session_state.full_name_local = st.text_input(
                    form_text["local_name_label"],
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
            form_text["full_name_label"], value=st.session_state.full_name_en
        )
        if local_name_allowed:
            st.session_state.full_name_local = st.text_input(
                form_text["local_name_label"],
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

    email_valid = is_valid_email(st.session_state.email)
    if st.session_state.email and not email_valid:
        st.error(
            "Invalid email format. Please use a valid address (e.g., user@domain.com)."
        )

    st.session_state.location = st.text_input(
        "Location / Address",
        value=st.session_state.location,
        placeholder=form_text["location_placeholder"],
    )

    birth_date = None
    if birthdate_allowed:
        birth_date = st.date_input(
            "Date of Birth",
            value=None,
            min_value=date(1950, 1, 1),
            max_value=date.today(),
            key="birth_date",
        )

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

    return photo_base64, birth_date, email_valid


def render_career_target_section(layout_rules):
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

    return target_position, expected_salary, employment_types, about_me


def render_experience_section(rules):
    form_text = rules["form_text"]
    st.header(f"3. {form_text['experience_section_title']}")

    exp_to_remove = None
    for idx, exp in enumerate(st.session_state.experience_list):
        eid = exp["id"]
        with st.container(border=False):
            st.markdown(f"**Experience #{idx + 1}**")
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
                    form_text["experience_period_label"],
                    value=exp["period"],
                    placeholder=form_text["experience_period_placeholder"],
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


def render_education_section(rules):
    form_text = rules["form_text"]
    st.header(f"4. {form_text['education_section_title']}")

    edu_to_remove = None
    for idx, edu in enumerate(st.session_state.education_list):
        uid = edu["id"]
        with st.container(border=False):
            st.markdown(f"**Education #{idx + 1}**")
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
                    form_text["education_period_label"],
                    value=edu["period"],
                    placeholder=form_text["education_period_placeholder"],
                    key=f"edu_period_{uid}",
                )
                edu["gpa"] = st.text_input(
                    form_text["gpa_label"],
                    value=edu["gpa"],
                    placeholder=form_text["gpa_placeholder"],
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


def render_skills_and_interests_section(layout_rules):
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

    return core_skills, interests


def render_certifications_section(rules):
    form_text = rules["form_text"]
    st.header("6. Certifications & Licenses")

    cert_to_remove = None
    for idx, cert in enumerate(st.session_state.certifications_list):
        cid = cert["id"]
        with st.container(border=False):
            st.markdown(f"**Certification / License #{idx + 1}**")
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
                    placeholder=form_text["certification_date_placeholder"],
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


def render_activities_section(rules):
    form_text = rules["form_text"]
    st.header("7. Leadership, Activities & Volunteering")

    act_to_remove = None
    for idx, act in enumerate(st.session_state.activities_list):
        aid = act["id"]
        with st.container(border=False):
            st.markdown(f"**Activity #{idx + 1}**")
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
                    placeholder=form_text["activity_period_placeholder"],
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


def render_jasoseo_section(layout_rules):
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