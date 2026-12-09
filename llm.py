"""LLM access through the Groq API. The key is read from GROQ_API_KEY (env var or .env file)."""
import functools
import json
import re

from groq import Groq

from config import GROQ_API_KEY, MODEL, REQUEST_TIMEOUT


class LLMUnavailable(Exception):
    """The API key is missing, or the API call failed."""


@functools.lru_cache(maxsize=1)
def _client() -> Groq:
    return Groq(api_key=GROQ_API_KEY, timeout=REQUEST_TIMEOUT)


def check_llm() -> tuple[bool, str]:
    """Return (ok, status). Never raises. Only checks that a key is set; call errors surface when the model is used."""
    if not GROQ_API_KEY:
        return False, "no_key"
    return True, "ok"


def _chat(system: str, user: str, json_mode: bool = False, temperature: float = 0.2) -> str:
    if not GROQ_API_KEY:
        raise LLMUnavailable("no_key")
    kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
    try:
        resp = _client().chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=temperature,
            **kwargs,
        )
    except Exception as e:  # bad key, rate limit, network, unknown model, etc.
        raise LLMUnavailable(f"API error: {e}") from e
    return (resp.choices[0].message.content or "").strip()


def llm_analysis(resume: str, jd: str) -> dict:
    """Ask the LLM for missing skills and suggested improvements. Returns {} fields on bad output."""
    system = ("You are an expert ATS and recruitment analyst. Respond with JSON only, "
              "using exactly the keys: missing_skills (list of strings), suggestions (list of strings). "
              "Base everything strictly on the resume and job description provided. Do not invent facts.")
    user = (f"JOB DESCRIPTION:\n{jd[:6000]}\n\nRESUME:\n{resume[:6000]}\n\n"
            "List up to 10 skills the job description requires that the resume does not show, "
            "and up to 8 specific, actionable suggestions to improve the resume for this job.")
    raw = _chat(system, user, json_mode=True)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", raw, re.S)
        data = json.loads(m.group(0)) if m else {}
    as_list = lambda v: [str(x) for x in v] if isinstance(v, list) else []
    return {"missing_skills": as_list(data.get("missing_skills")), "suggestions": as_list(data.get("suggestions"))}


def optimize_resume(resume: str, jd: str, missing_keywords: list[str]) -> str:
    """Rewrite the resume as ATS-friendly Markdown without fabricating experience."""
    system = (
        "You are an expert resume writer. Rewrite the candidate's resume so it is tailored to the job description "
        "and ATS-friendly. Rules: use ONLY facts present in the original resume; never invent employers, titles, "
        "dates, qualifications, metrics or skills; use the job description's wording where the candidate genuinely "
        "has the experience; start bullets with strong action verbs; keep a single-column layout with standard "
        "headings (Summary, Skills, Experience, Education, Certifications); no tables, icons or images. "
        "Output Markdown only: '# Name', contact line, '## Section' headings, '- ' bullets. No commentary."
    )
    user = (f"JOB DESCRIPTION:\n{jd[:6000]}\n\nORIGINAL RESUME:\n{resume[:8000]}\n\n"
            f"Keywords from the job description missing from the resume (include only if the candidate's "
            f"experience genuinely supports them): {', '.join(missing_keywords[:25]) or 'none'}\n\n"
            "Write the optimized resume now.")
    out = _chat(system, user, temperature=0.3)
    out = re.sub(r"^```(?:markdown)?\s*|\s*```$", "", out.strip())
    return out
