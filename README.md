# GeoResume: Your Global Resume Companion (Project Proposal)

Welcome to the upcoming repository for **GeoResume**! This open-source Python tool is being developed as a final project for the **Open-Source Software course**. 

The goal of this project is to take the headache out of applying for jobs abroad by helping job seekers automatically format and check their resumes based on the unique, often unspoken hiring rules of different countries (such as the US, South Korea, Japan, or the EU).

---

### The Problem & The Vision

Job hunting internationally is tricky because formatting rules change completely at every border:
* **In the US**, putting a photo or your birth date on a resume is a huge red flag due to anti-discrimination laws.
* **In South Korea or Japan**, omitting your photo, age, or using the wrong layout means your application might not even be opened.

**GeoResume** aims to solve this. The vision is simple: you fill out your career details **just once**, and the app automatically reshapes your data, changes the layout, and flags regional mistakes for you.

---

### Features I plan to add

* **Write Once, Export Anywhere**  
  A central data input (compatible with the global *JSON Resume* standard) that instantly turns your profile into a clean US-style one-pager or a traditional Korean grid-style application.
* **Smart Local Validation Engine**  
  Automated warnings based on the selected target country. For example, if you choose "United States" but keep your profile picture, the app will gently warn you to remove it.
* **Modular Community-Driven Architecture**  
  All country rules, mandatory fields, and layouts will be stored in simple, modular text/JSON configuration files. This allows open-source contributors to easily add guidelines for new countries (e.g., France, Germany, Brazil) in the future.
* **Friendly Web Interface**  
  A clean and beginner-friendly web UI running straight in the browser, making the tool accessible to everyone without touching the command line.

---

### Tech Stack I plan to use

| Technology | Role in Project | Why Chosen |
| :--- | :--- | :--- |
| **Python** | Core Language | Readable, beginner-friendly, perfect for open-source. |
| **Streamlit** | Web Interface | Allows building a beautiful UI using 100% Python (no JS, HTML or CSS). |
| **Jinja2** | HTML Templating | Serves as the engine to inject data into country-specific layouts. |
| **WeasyPrint** | PDF Generation | Compiles styled layouts into professional, print-ready PDFs. |