"""Deterministic keyword matching and ATS scoring. Runs fully offline, no LLM needed."""
import re

STOPWORDS = set("""
a about above after again all also am an and any are as at be because been before being below between both but by can
could did do does doing down during each few for from further had has have having he her here hers him his how i if in
into is it its just me more most my no nor not of off on once only or other our out over own per same she should so some
such than that the their them then there these they this those through to too under until up us very was we were what
when where which while who whom why will with would you your yours must may might shall etc eg ie
experience experienced work working years year role roles team teams ability able strong excellent good great looking
join company candidate candidates position responsibilities responsibility requirements required preferred plus
including include includes using use used within across new help helps need needs
""".split())

# Multi-word skills worth matching as phrases.
PHRASES = [
    "machine learning", "deep learning", "data analysis", "data science", "data engineering", "project management",
    "product management", "stakeholder management", "software development", "rest api", "ci/cd", "unit testing",
    "version control", "cloud computing", "natural language processing", "business analysis", "agile", "scrum",
    "problem solving", "customer service", "team leadership", "power bi", "sql server", "node.js", "react.js",
    "microservices", "devops", "etl", "user experience", "quality assurance", "test automation",
]


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z][a-z0-9+#./-]*[a-z0-9+#]|[a-z]", text.lower())


def extract_keywords(text: str, limit: int = 40) -> list[str]:
    """Rank candidate keywords (single words and known phrases) by frequency."""
    low = text.lower()
    counts: dict[str, int] = {}
    for p in PHRASES:
        n = len(re.findall(r"(?<![a-z0-9])" + re.escape(p) + r"(?![a-z0-9])", low))
        if n:
            counts[p] = n + 2  # boost phrases
    in_phrase = {w for p in counts for w in p.split()}  # avoid double-counting "machine"/"learning"
    for t in _tokens(text):
        t = t.strip(".-/")
        if len(t) < 3 or t in STOPWORDS or t.isdigit() or t in in_phrase:
            continue
        counts[t] = counts.get(t, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return [k for k, _ in ranked[:limit]]


def _present(keyword: str, resume_low: str, resume_tokens: set[str]) -> bool:
    if " " in keyword:
        return keyword in resume_low
    if keyword in resume_tokens:
        return True
    # light stemming: manage/managed/managing, test/testing
    stem = re.sub(r"(ing|ed|es|s|ion|ions)$", "", keyword)
    return len(stem) >= 4 and any(t.startswith(stem) for t in resume_tokens)


def compare(resume: str, jd: str) -> dict:
    jd_keywords = extract_keywords(jd)
    resume_low = resume.lower()
    rtokens = set(t.strip(".-/") for t in _tokens(resume))
    matching = [k for k in jd_keywords if _present(k, resume_low, rtokens)]
    missing = [k for k in jd_keywords if k not in matching]
    score = round(100 * len(matching) / len(jd_keywords)) if jd_keywords else 0
    return {"score": score, "matching": matching, "missing": missing, "jd_keywords": jd_keywords}
