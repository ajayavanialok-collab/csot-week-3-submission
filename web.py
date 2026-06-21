import os
import requests


def web_search(query):
    api_key = os.getenv("SERPER_API_KEY")

    if not api_key:
        return {"error": "SERPER_API_KEY not found in .env"}

    url = "https://google.serper.dev/search"
    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json"
    }

    payload = {"q": query}

    response = requests.post(url, headers=headers, json=payload, timeout=10)

    if response.status_code != 200:
        return {"error": "Serper search failed", "status": response.status_code}

    data = response.json()

    results = []
    for item in data.get("organic", [])[:5]:
        results.append({
            "title": item.get("title"),
            "url": item.get("link"),
            "snippet": item.get("snippet")
        })

    return {"query": query, "results": results}


def web_fetch(url):
    response = requests.get(url, timeout=10)
    return {
        "url": url,
        "content": response.text[:5000],
        "truncated": len(response.text) > 5000
    }