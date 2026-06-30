# AI-Powered Resume Ranker

A Flask application that ranks candidate resumes against a job description using NLP techniques.

## Features

- Upload multiple resumes in PDF, TXT, DOCX, or DOC format.
- Paste or load a sample job description.
- Text extraction for PDF resumes.
- SpaCy-based preprocessing with a safe fallback when the English model is unavailable.
- TF-IDF similarity scoring using scikit-learn.
- Keyword and skill coverage scoring.
- Candidate ranking table with matched and missing skills.
- Downloadable HR report as CSV.
- Sample job description and resumes included.

## Project Structure

```text
resume-ranker/
  app.py
  requirements.txt
  data/
    sample_job_description.txt
    sample_resumes/
      ananya_data_analyst.txt
      rahul_backend_engineer.txt
      meera_machine_learning_engineer.txt
  resume_ranker/
    __init__.py
    config.py
    extraction.py
    nlp.py
    scoring.py
    reports.py
  static/
    styles.css
    app.js
  templates/
    index.html
  uploads/
    .gitkeep
  reports/
    .gitkeep
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

Python 3.11 or 3.12 is recommended for the full SpaCy and scikit-learn setup. On newer Python versions, the app still runs with lightweight fallback NLP and similarity scoring, but PDF extraction may require installing a compatible PyMuPDF wheel when available.

The SpaCy model is recommended. If it is not installed, the app still runs with a lightweight fallback tokenizer.

## Run

```bash
python app.py
```

Open `http://127.0.0.1:5000`.

## Real-World Usage Notes

- Keep candidate consent and local hiring laws in mind before processing resumes.
- Use the score as a decision-support signal, not as the only hiring decision.
- Customize `resume_ranker/config.py` with your organization-specific skills.
- Review matched and missing skills manually before rejecting candidates.
