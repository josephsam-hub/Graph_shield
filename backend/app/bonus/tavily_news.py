# app/bonus/tavily_news.py - Financial News Context Enhancement
import os
from typing import List, Dict, Optional

def search_financial_news(patterns: List[str]) -> Optional[str]:
    """Search for relevant financial fraud news. Returns a short context string or None."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return None
    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=api_key)
        pattern_keywords = " OR ".join(patterns[:3])
        results = client.search(
            f"financial fraud money laundering India 2026 {pattern_keywords}",
            search_depth="basic",
            max_results=2
        )
        titles = [r.get("title", "") for r in results.get("results", [])[:2] if r.get("title")]
        return " | ".join(titles) if titles else None
    except Exception as e:
        print(f"Tavily search failed: {e}")
        return None


async def enhance_explanation_with_news(patterns: List[str], base_explanation: str) -> str:
    """Enhance AI explanation with real-world news context (sync Tavily wrapped)."""
    context = search_financial_news(patterns)
    if context:
        return f"{base_explanation}\n\nRECENT CONTEXT: Similar patterns in recent news: {context}"
    return base_explanation
