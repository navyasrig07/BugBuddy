import os
import requests

def try_nebius(title, description, environment, related_issues):
    key = os.getenv("NEBIUS_API_KEY")
    model = os.getenv("NEBIUS_MODEL", "meta-llama/Llama-3.3-70B-Instruct")
    if not key:
        return None
    context = "\n".join(
        f"- {x['title']}: {x['description']}" for x in related_issues
    ) or "No similar local sample issues found."
    prompt = f"""Act as a careful open-source issue triage assistant.
Analyse this bug report. Do not claim certainty about root cause.
Title: {title}
Description: {description}
Environment: {environment or 'Not provided'}
Potentially related sample issues:
{context}
Return a concise summary, likely causes, missing reproduction details, suggested priority (High/Medium/Low), and safe next steps."""
    try:
        response = requests.post(
            "https://api.tokenfactory.nebius.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
                "max_tokens": 700,
            },
            timeout=45,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except (requests.RequestException, ValueError, KeyError, IndexError):
        return None

def generate_ai_analysis(title, description, environment=""):
    """Explicitly labelled deterministic fallback for offline demo use."""
    text = f"{title} {description}".lower()
    if "crash" in text or "data loss" in text:
        priority = "High"
    elif "typo" in text or "alignment" in text:
        priority = "Low"
    else:
        priority = "Medium"
    return {
        "mode": "MOCK",
        "priority": priority,
        "summary": f"Demo analysis for: {title}. Review reproduction steps and logs before confirming a cause.",
        "note": "This is a local mock response, not a Nebius model response."
    }
