import re
from difflib import SequenceMatcher

def _tokens(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))

def similarity(a, b):
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0
    jaccard = len(ta & tb) / max(1, len(ta | tb))
    sequence = SequenceMatcher(None, a.lower(), b.lower()).ratio()
    return round((0.7 * jaccard + 0.3 * sequence) * 100)

def analyze_report(title, description, environment, sample_issues):
    combined = f"{title} {description}".lower()
    missing = []
    if not re.search(r"\b(step|steps|reproduce|click|open|go to|1\.)\b", combined):
        missing.append("Steps to reproduce the issue")
    if not re.search(r"\b(expected|should|expect)\b", combined):
        missing.append("Expected behaviour")
    if not re.search(r"\b(actual|instead|but|doesn't|does not|not working|crash|error)\b", combined):
        missing.append("Actual behaviour or exact error message")
    if not environment.strip():
        missing.append("Environment: operating system, browser and application version")

    high_terms = ["crash", "data loss", "security", "cannot access", "outage", "all users"]
    low_terms = ["typo", "cosmetic", "alignment", "colour", "color", "spacing"]
    if any(term in combined for term in high_terms):
        priority = "High"
    elif any(term in combined for term in low_terms):
        priority = "Low"
    else:
        priority = "Medium"

    if "login" in combined or "sign in" in combined:
        causes = ["A client-side JavaScript error may stop the click handler.", "The authentication request may not be sent or may be rejected."]
        suggestions = ["Open the browser developer console and check for JavaScript errors.", "Inspect the Network tab to see whether the authentication request is sent and what response it returns."]
        labels = ["authentication", "frontend"]
    elif "upload" in combined or "file" in combined:
        causes = ["The upload size limit may be exceeded.", "The server may run out of memory or reject the file type."]
        suggestions = ["Check server upload-size limits and accepted file types.", "Review server logs and test with a smaller file."]
        labels = ["upload", "backend"]
    else:
        causes = ["A recent code change may have introduced a regression.", "The issue may depend on browser, operating system or application configuration."]
        suggestions = ["Reproduce the issue with clear steps.", "Collect the exact error message and relevant application logs.", "Compare behaviour in a clean environment."]
        labels = ["bug", "needs-triage"]

    summary = f"The report describes: {title.strip()}. More context may be needed to reproduce and confirm the cause."
    return {
        "summary": summary,
        "priority": priority,
        "missing": missing,
        "causes": causes,
        "suggestions": suggestions,
        "labels": labels,
    }
