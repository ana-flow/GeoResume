# GeoResume

GeoResume is a small educational MVP built with Streamlit. It uses a reusable profile to generate country-specific HTML resumes for the United States and South Korea.

## Features

- Import JSON Resume files and map the supported sections—basics, work, education, skills, certificates, volunteer experience, and interests—to the existing form.
- Export profiles as JSON Resume. GeoResume-specific fields and text that does not map cleanly to the standard are stored in the namespaced `custom.georesume` extension; photos are not included in the exported profile.
- Import existing GeoResume profile files with `version: "1.0"`.
- Select a target country from the available `rules/*.json` files. Rules provide the country name, template filename, simple form labels, hints, visibility settings, and recommendation messages.
- Generate and download HTML using separate country templates. The HTML can be printed or saved as PDF from a browser; GeoResume does not generate PDFs itself.
- Show a small set of profile-based recommendations. These are informational suggestions, not legal advice or a guarantee that a resume meets local or employer requirements.

## Scope and limitations

Only the United States and South Korea are currently configured. Adding a country requires a rules file and, depending on its document layout or unique fields, may also require a template or code changes. The JSON Resume adapter handles the sections listed above rather than every section in the full standard. Recommendation conditions are explicitly supported in Python; country JSON files cannot define or execute arbitrary logic.

## Run locally

Use a Python environment with `pip`, then install the dependencies and start Streamlit:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, choose a target country, fill in or import a profile, and generate the HTML resume.

## Technology

- Python and Streamlit for the application and web interface.
- Jinja2 for rendering the country-specific HTML templates.