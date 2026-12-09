"""PDF text extraction (PyMuPDF) and PDF generation (ReportLab)."""
import io
import re
from xml.sax.saxutils import escape

import pymupdf as fitz  # PyMuPDF
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer


def extract_text(pdf_bytes: bytes) -> str:
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        pages = [page.get_text("text") for page in doc]
    return "\n".join(pages).strip()


def _inline(text: str) -> str:
    """Escape XML then convert **bold** and *italic* to ReportLab tags."""
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", text)
    return text


def markdown_to_pdf(markdown: str) -> bytes:
    """Render simple Markdown (#, ##, ###, bullets, paragraphs) as a clean single-column ATS PDF."""
    base = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=base["Normal"], fontName="Helvetica", fontSize=10, leading=13)
    h1 = ParagraphStyle("h1", parent=body, fontName="Helvetica-Bold", fontSize=18, leading=22, spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=body, fontName="Helvetica-Bold", fontSize=12, leading=15,
                        spaceBefore=10, spaceAfter=3)
    h3 = ParagraphStyle("h3", parent=body, fontName="Helvetica-Bold", fontSize=10.5, leading=13, spaceBefore=4)

    story, bullets = [], []

    def flush():
        nonlocal bullets
        if bullets:
            story.append(ListFlowable([ListItem(Paragraph(_inline(b), body)) for b in bullets],
                                      bulletType="bullet", start="•", leftIndent=14))
            bullets = []

    for raw in markdown.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush()
            story.append(Spacer(1, 4))
            continue
        m = re.match(r"^\s*[-*•]\s+(.*)", line)
        if m:
            bullets.append(m.group(1))
            continue
        flush()
        if line.startswith("### "):
            story.append(Paragraph(_inline(line[4:]), h3))
        elif line.startswith("## "):
            story.append(Paragraph(_inline(line[3:]), h2))
        elif line.startswith("# "):
            story.append(Paragraph(_inline(line[2:]), h1))
        else:
            story.append(Paragraph(_inline(line), body))
    flush()

    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                      topMargin=1.8 * cm, bottomMargin=1.8 * cm, title="Optimized resume").build(story)
    return buf.getvalue()
