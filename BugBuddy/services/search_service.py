import os
import requests
from services.analyzer import similarity

def search_related_issues(title, description, sample_issues, threshold=18):
    query = f"{title} {description}"
    matches = []
    for issue in sample_issues:
        score = similarity(query, issue["title"] + " " + issue["description"])
        if score >= threshold:
            matches.append({
                **issue,
                "similarity": score,
            })
    return sorted(matches, key=lambda x: x["similarity"], reverse=True)[:5]

def try_tavily(title, description):
    key = os.getenv("TAVILY_API_KEY")
    if not key:
        return None
    try:
        response = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key": key,
                "query": f"software issue {title}: {description}",
                "search_depth": "basic",
                "max_results": 4,
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        return data.get("results", [])
    except (requests.RequestException, ValueError):
        return None
