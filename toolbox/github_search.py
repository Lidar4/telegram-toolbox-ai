from __future__ import annotations

import httpx
from .config import settings

GITHUB_API = "https://api.github.com"


async def search_repositories(query: str, limit: int = 5) -> list[dict]:
    query = query.strip()
    if not query:
        return []
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"
    async with httpx.AsyncClient(timeout=20, headers=headers) as client:
        response = await client.get(f"{GITHUB_API}/search/repositories", params={"q": query, "sort": "stars", "order": "desc", "per_page": min(max(limit, 1), 10)})
        response.raise_for_status()
        payload = response.json()
    results = []
    for item in payload.get("items", []):
        results.append({
            "name": item.get("full_name", "unknown"),
            "url": item.get("html_url", ""),
            "description": item.get("description") or "No description provided.",
            "stars": item.get("stargazers_count", 0),
            "language": item.get("language") or "Not specified",
            "license": (item.get("license") or {}).get("spdx_id", "Check repository license"),
            "updated": item.get("updated_at", ""),
        })
    return results
