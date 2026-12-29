import json
import urllib.request
from gateway.retrieval_pipeline.types import Candidate

def rerank(query: str, candidates: list[Candidate], endpoint: str) -> list[Candidate]:
    if not candidates or not endpoint:
        raise ValueError("reranker error: candidates/endpoint is(are) empty")

    items = [candidate.item for candidate in candidates]
    items_texts = [" ".join([
        item["title"],
        item["description"], 
        item["summary"], 
        " ".join(item["tags"]), 
        " ".join(item["topics"]), 
        item.get("note") or "",
        ]) for item in items]

    body = json.dumps({"query": query, "documents": items_texts}).encode("utf-8")
    url = endpoint + "/v1/rerank"

    request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)

    try:
        results = data["results"]
        results = sorted(results, key=lambda result: result["relevance_score"], reverse=True)
        candidates = [Candidate(source="reranker", item=items[result["index"]], score=result["relevance_score"]) for result in results]
    except (KeyError, IndexError, TypeError) as e:
        raise ValueError(f"reranker error: malformed response: {e}") from e

    return candidates
