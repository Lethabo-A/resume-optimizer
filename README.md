# AI Resume Optimizer

Tailor a PDF resume to a job description. The AI steps use the Groq API.

**Data notice:** resume and job description text is sent to Groq for skills gaps, suggestions and the rewrite. Check Groq's current data terms and your organisation's policy before using real resumes. Use made-up resumes for testing.

## Setup

1. Create an API key at https://console.groq.com/keys
2. In the project folder, create a file named `.env` (no `.txt` extension) containing:
   ```
   GROQ_API_KEY=your-key
   ```
   `.env` is listed in `.gitignore`. Never commit it.
3. Install dependencies:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Run: `streamlit run app.py`

The model is set in `config.py` (default `llama-3.3-70b-versatile`). To use another, add `GROQ_MODEL=model-name` to `.env`. Current names: https://console.groq.com/docs/models

## How it works

- `pdf_utils.py`: PyMuPDF text extraction, ReportLab Markdown-to-PDF.
- `analysis.py`: keyword matching and the 0-100 ATS score. No LLM, so it works without a key and offline.
- `llm.py`: Groq calls for skills gaps, suggestions and the rewrite.

The score is the share of top job-description keywords found in the resume. It is a rough guide, not a real ATS result.
Scanned PDFs without a text layer are not supported (no OCR).
