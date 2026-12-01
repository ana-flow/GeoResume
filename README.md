# GeoResume

GeoResume is a smart resume builder that uses a single JSON profile to generate localized HTML resumes for the United States and South Korea. Designed for international job seekers, it automatically adapts your layout and fields to strict local standards — helping your application look native and pass initial recruiter screening.

![img.png](img.png)

## Features

- Import a JSON Resume file and edit its basic information, work history, education, skills, certificates, volunteer experience, and interests. Other JSON Resume sections and extra basic fields are kept when you export the profile, but are not editable in the GeoResume form.
- Export a profile as a JSON Resume. Extra GeoResume fields are saved in `custom.georesume`; photos are not included in the exported file.
- Choose the United States or South Korea. Each country has its own resume layout and form guidance.
- Generate and download an HTML resume. You can print it or save it as a PDF from your browser; GeoResume does not create PDF files itself.
- See profile-based suggestions. They are informational and are not legal advice or a guarantee that a resume meets local or employer requirements.
- Light and Dark Modes available.

![img_1.png](img_1.png)

![img_2.png](img_2.png)

## JSON Resume

GeoResume supports the [JSON Resume format](https://jsonresume.org/). See the [JSON Resume schema](https://github.com/jsonresume/resume-schema) for its structure. GeoResume has its own code for importing and exporting this format; the format and schema are external references, not code included in the project.

## Scope and limitations

Only the United States and South Korea are currently available. Other JSON Resume sections may be kept in the exported file, but cannot be edited in GeoResume. Suggestions are based on simple rules and do not replace local or employer requirements.

## Run locally

The `requirements.txt` file tells `pip` which packages to install; the app does not read this file when it runs. From the project folder, install the packages and start GeoResume:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the address shown in the terminal. Choose a country, fill in your details or upload a JSON Resume file, then select **Generate Resume** to preview and download the HTML.

## Run tests

From the project folder, run:

```bash
python -m unittest discover -s tests
```

## Technology

- Python and its standard library for common tasks such as reading JSON, working with dates, and escaping HTML.
- Streamlit for the web interface.
- Jinja2 for rendering the resume templates.
- MarkupSafe for safely displaying generated HTML links.

## Authorship and license

The GeoResume application code—including its form, country rules, templates, and JSON Resume import/export code—is the project author's implementation. JSON Resume and its schema are external format references; Streamlit, Jinja2, and MarkupSafe are third-party libraries.
The project is maintained by Anastasiia Stepanova; see the [MIT license](LICENSE) and [public source repository](https://github.com/ana-flow/GeoResume).