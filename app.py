"""AI Resume Optimizer - Streamlit UI. The AI steps call an external API."""
import streamlit as st

import analysis
import llm
import pdf_utils

st.set_page_config(page_title="AI Resume Optimizer", page_icon="📄", layout="wide")
st.title("AI Resume Optimizer")
st.caption("Resume and job description text is sent to an external AI service for the AI steps. "
           "The keyword score runs on your machine.")


def show_key_help():
    st.error("No API key found.")
    st.markdown(
        "**How to add your key**\n"
        "1. Create a key at https://console.groq.com/keys\n"
        "2. In the project folder, create a file named `.env` containing `GROQ_API_KEY=your-key`\n"
        "3. Restart the app."
    )


# ---------- steps 1-3: upload + preview ----------
uploaded = st.file_uploader("1. Upload your resume (PDF)", type=["pdf"])
if uploaded:
    try:
        text = pdf_utils.extract_text(uploaded.getvalue())
    except Exception as e:
        st.error(f"Could not read that PDF: {e}")
        text = ""
    if uploaded.file_id != st.session_state.get("file_id"):
        st.session_state.update(file_id=uploaded.file_id, resume_text=text, result=None, optimized=None)
    if not text:
        st.warning("No text found. Scanned or image-only PDFs need OCR, which this app does not do.")
    with st.expander("2. Extracted text preview", expanded=True):
        st.session_state.resume_text = st.text_area("You can correct the extracted text here",
                                                    st.session_state.resume_text, height=250)

# ---------- step 4: job description ----------
jd = st.text_area("3. Paste the job description", height=220)

# ---------- steps 5-7: analyse ----------
if st.button("Analyze Resume", type="primary"):
    resume = st.session_state.get("resume_text", "")
    if not resume.strip() or not jd.strip():
        st.error("Upload a resume with readable text and paste a job description first.")
    else:
        result = analysis.compare(resume, jd)
        result.update(llm_missing=[], suggestions=[], llm_error=None)
        ok, status = llm.check_llm()
        if ok:
            with st.spinner("Finding skills gaps and suggestions..."):
                try:
                    r = llm.llm_analysis(resume, jd)
                    result["llm_missing"], result["suggestions"] = r["missing_skills"], r["suggestions"]
                except Exception as e:
                    result["llm_error"] = f"The model call failed: {e}"
        else:
            result["llm_error"] = status
        st.session_state.result = result
        st.session_state.optimized = None

res = st.session_state.get("result")
if res:
    st.divider()
    c1, c2 = st.columns([1, 3])
    c1.metric("ATS match score", f"{res['score']} / 100")
    c1.progress(res["score"] / 100)
    c2.markdown("**Matching keywords**")
    c2.write(", ".join(res["matching"]) or "None found")
    c2.markdown("**Missing keywords**")
    c2.write(", ".join(res["missing"]) or "None")

    if res["llm_error"] == "no_key":
        show_key_help()
        st.info("The keyword score above works without a key. Skills gaps, suggestions and the rewrite need one.")
    elif res["llm_error"]:
        st.error(res["llm_error"])
    else:
        a, b = st.columns(2)
        a.subheader("Missing skills")
        for s in res["llm_missing"] or ["None identified"]:
            a.markdown(f"- {s}")
        b.subheader("Suggested improvements")
        for s in res["suggestions"] or ["None identified"]:
            b.markdown(f"- {s}")

    # ---------- steps 8-9: optimise + download ----------
    st.divider()
    if st.button("Generate optimized resume"):
        ok, status = llm.check_llm()
        if not ok:
            show_key_help()
        else:
            with st.spinner("Rewriting your resume..."):
                try:
                    st.session_state.optimized = llm.optimize_resume(
                        st.session_state.resume_text, jd, res["missing"])
                except Exception as e:
                    st.error(f"The model call failed: {e}")

    if st.session_state.get("optimized"):
        st.subheader("Optimized resume")
        st.caption("Review every line. The model can misstate facts, so check it against your original.")
        edited = st.text_area("Edit before downloading", st.session_state.optimized, height=450)
        d1, d2 = st.columns(2)
        d1.download_button("Download Markdown", edited, "optimized_resume.md", "text/markdown")
        d2.download_button("Download PDF", pdf_utils.markdown_to_pdf(edited),
                           "optimized_resume.pdf", "application/pdf")
        with st.expander("Preview"):
            st.markdown(edited)
