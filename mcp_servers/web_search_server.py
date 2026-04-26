"""
Web Search MCP Server (MCP #4)
==============================
Search the web for destination info, restaurants, and reviews.

Tools:
- search_destination: Search for travel destination info
- search_place: Search for a specific restaurant/place
- search_general: General web search
"""

import json
from fastmcp import FastMCP
from duckduckgo_search import DDGS

mcp = FastMCP("WebSearchServer")


@mcp.tool()
async def search_destination(destination: str, language: str = "vi") -> str:
    """Search for travel destination information including reviews, tips, and warnings.

    Args:
        destination: Name of the destination (e.g., "Đà Lạt", "Phú Quốc").
        language: Search language, default "vi" for Vietnamese.

    Returns:
        JSON array of search results with title, body, and href.
    """
    queries = [
        f"{destination} du lịch đánh giá review",
        f"{destination} lưu ý kinh nghiệm du lịch",
        f"{destination} địa điểm nên đến",
    ]

    all_results = []
    with DDGS() as ddgs:
        for query in queries:
            try:
                results = list(ddgs.text(query, max_results=5, region="vn-vi"))
                all_results.extend(results)
            except Exception:
                continue

    # Deduplicate by href
    seen = set()
    unique = []
    for r in all_results:
        href = r.get("href", "")
        if href not in seen:
            seen.add(href)
            unique.append({
                "title": r.get("title", ""),
                "body": r.get("body", ""),
                "url": href,
            })

    return json.dumps(unique[:15], ensure_ascii=False, indent=2)


@mcp.tool()
async def search_place(
    place_name: str,
    location: str = "",
) -> str:
    """Search for a specific restaurant, cafe, or attraction.

    Args:
        place_name: Name of the place (e.g., "Quán cà phê XYZ").
        location: City/area for context (e.g., "Đà Lạt").

    Returns:
        JSON array of search results about the place.
    """
    query = f"{place_name} {location} review đánh giá".strip()

    results = []
    with DDGS() as ddgs:
        try:
            results = list(ddgs.text(query, max_results=8, region="vn-vi"))
        except Exception as e:
            return json.dumps({"error": str(e)})

    formatted = []
    for r in results:
        formatted.append({
            "title": r.get("title", ""),
            "body": r.get("body", ""),
            "url": r.get("href", ""),
        })

    return json.dumps(formatted, ensure_ascii=False, indent=2)


@mcp.tool()
async def search_general(query: str, max_results: int = 10) -> str:
    """Perform a general web search.

    Args:
        query: Search query string.
        max_results: Maximum number of results (default 10).

    Returns:
        JSON array of search results.
    """
    results = []
    with DDGS() as ddgs:
        try:
            results = list(ddgs.text(query, max_results=max_results))
        except Exception as e:
            return json.dumps({"error": str(e)})

    formatted = []
    for r in results:
        formatted.append({
            "title": r.get("title", ""),
            "body": r.get("body", ""),
            "url": r.get("href", ""),
        })

    return json.dumps(formatted, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run()
