import re
import requests


def normalize_arxiv_id(paper_id):
    paper_id = paper_id.strip()
    paper_id = paper_id.replace("https://arxiv.org/abs/", "")
    paper_id = paper_id.replace("http://arxiv.org/abs/", "")
    paper_id = paper_id.replace("https://arxiv.org/pdf/", "")
    paper_id = paper_id.replace("http://arxiv.org/pdf/", "")
    paper_id = paper_id.replace(".pdf", "")
    paper_id = re.sub(r"v\d+$", "", paper_id)
    return paper_id


def paper_search(query):
    url = "https://huggingface.co/api/papers/search"
    response = requests.get(url, params={"q": query}, timeout=10)

    if response.status_code != 200:
        return {"error": "HF Papers search failed", "status": response.status_code}

    papers = response.json()

    return {
        "results": [
            {
                "id": p.get("id"),
                "title": p.get("title"),
                "summary": p.get("summary") or p.get("snippet"),
                "url": f"https://huggingface.co/papers/{p.get('id')}"
            }
            for p in papers[:5]
        ]
    }


def read_paper(paper_id):
    clean_id = normalize_arxiv_id(paper_id)

    hf_url = f"https://huggingface.co/papers/{clean_id}.md"
    response = requests.get(hf_url, timeout=10)

    if response.status_code == 200:
        text = response.text
        return {
            "paper_id": clean_id,
            "source": "huggingface",
            "content": text[:6000],
            "truncated": len(text) > 6000
        }

    arxiv_url = f"https://arxiv.org/abs/{clean_id}"
    fallback = requests.get(arxiv_url, timeout=10)

    return {
        "paper_id": clean_id,
        "source": "arxiv_fallback",
        "content": fallback.text[:6000],
        "truncated": len(fallback.text) > 6000
    }