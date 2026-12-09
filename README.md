# AI Resume Optimizer

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://resume-optimizer-lethaboanyanwu.streamlit.app/)

Upload your resume as a PDF, paste a job description, and see how well they match. The app scores your resume against the job, lists the skills you are missing, suggests improvements, and rewrites your resume to fit the role.

**Try it:** https://resume-optimizer-lethaboanyanwu.streamlit.app/

> **Privacy:** the AI steps send your resume and job description text to an external AI service. Do not upload anything you are not comfortable sharing. Use a made-up resume to try it out.

## What it does

1. **Reads your PDF.** It extracts the text and shows it to you, so you can fix any extraction errors before analysing.
2. **Scores the match.** It pulls the top keywords from the job description and checks how many appear in your resume. You get a score out of 100, plus lists of matching and missing keywords.
3. **Finds skills gaps.** An AI model lists the skills the job asks for that your resume does not show.
4. **Suggests improvements.** You get specific, actionable changes for this job.
5. **Rewrites your resume.** It produces an ATS-friendly version in a single-column layout with standard headings. You can edit it, then download it as Markdown or PDF.

## How the score works

The score is the share of the job description's top keywords (up to 40) that appear in your resume. It matches known multi-word skills such as "machine learning" and "ci/cd" as phrases, and it allows simple word endings (manage, managed, managing). It runs on your machine with no AI involved.

It is a rough guide. It is not the result a real applicant tracking system would give you.

## Check the rewrite

The rewrite is written by an AI model. It is told to use only facts from your original resume, but models still add details that are not there, such as job titles or responsibilities. Read every line against your original before you send it to anyone.

## Run it locally

You need Python 3.10 or later and a Groq API key from https://console.groq.com/keys.

```
git clone https://github.com/Lethabo-A/resume-optimizer.git
cd resume-optimizer
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a file named `.env` in the project folder (no `.txt` extension):

```
GROQ_API_KEY=your-key
```

Then start the app:

```
streamlit run app.py
```

`.env` is in `.gitignore`. Never commit it.

To use a different model, add `GROQ_MODEL=model-name` to `.env`. Current model names are at https://console.groq.com/docs/models.

## Deploy your own copy

1. Fork this repository.
2. Create an app at https://share.streamlit.io, with `app.py` as the main file.
3. In the app's **Settings > Secrets**, add:
   ```
   GROQ_API_KEY = "your-key"
   ```

Anyone with the link can use your key's quota. Set a spending limit in the Groq console, or restrict who can view the app in the Streamlit sharing settings.

## Project structure

| File | Purpose |
|------|---------|
| `app.py` | Streamlit interface |
| `analysis.py` | Keyword extraction and the 0-100 score |
| `llm.py` | AI calls for skills gaps, suggestions and the rewrite |
| `pdf_utils.py` | PDF text extraction (PyMuPDF) and PDF export (ReportLab) |
| `config.py` | Settings and environment variables |

## Built with

Python, [Streamlit](https://streamlit.io), [PyMuPDF](https://pymupdf.readthedocs.io), [ReportLab](https://www.reportlab.com), and the [Groq](https://groq.com) API.

## Known limits

- Scanned or image-only PDFs have no text layer. The app has no OCR, so it cannot read them.
- The keyword score ignores context. A skill mentioned in passing counts the same as one you used for years.
- The AI rewrite can invent details. Always review it.
- The keyword list is built for common tech and business roles. Other fields may score less accurately.

## Roadmap

This project is still in development. Planned changes will be added here.
