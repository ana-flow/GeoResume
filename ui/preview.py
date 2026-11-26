# HTML loading, Live Document Preview
import streamlit as st
import streamlit.components.v1 as components
from core.resume_renderer import make_preview_html

def render_preview_section():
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