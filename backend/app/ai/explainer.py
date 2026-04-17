import anthropic
import os
from typing import List, Dict

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def generate_explanation(
    account_id: str,
    score: float,
    detectors_fired: List[Dict],
    top_transactions: List[Dict]
) -> str:
    """
    Call Claude to generate investigator-friendly explanation.
    Optionally enriched with Tavily news context and Mem0 historical memory.
    """
    detector_summary = "\n".join([
        f"- {d['detector_name']}: {d['evidence']} (confidence {d['confidence']:.0%})"
        for d in detectors_fired
    ])

    txn_summary = "\n".join([
        f"- Rs.{t['amount']/100000:.1f}L transferred to {t.get('to_account', t.get('to', 'unknown'))} "
        f"at {t.get('timestamp', t.get('ts', ''))} via {t.get('channel', 'unknown')}"
        for t in top_transactions[:5]
    ])

    # Bonus: Tavily news context
    news_context = ""
    try:
        from app.bonus.tavily_news import search_financial_news
        patterns = [d['detector_name'] for d in detectors_fired]
        news = search_financial_news(patterns)
        if news:
            news_context = f"\nRecent news context: {news}"
    except Exception:
        pass

    # Bonus: Mem0 historical context
    memory_context = ""
    try:
        from app.bonus.mem0_memory import get_historical_context
        primary = detectors_fired[0]['detector_name'] if detectors_fired else ""
        if primary:
            similar = get_historical_context(primary)
            if similar:
                memory_context = f"\nHistorical cases with similar pattern: {len(similar)} prior cases detected."
    except Exception:
        pass

    prompt = f"""You are a banking fraud analyst writing a Suspicious Transaction
Report (STR) explanation for FIU-IND submission.

Account: {account_id}
Risk Score: {score}/100

Fraud patterns detected:
{detector_summary}

Recent transactions:
{txn_summary}{news_context}{memory_context}

Write a clear, factual, 2-3 sentence explanation of why this
account is suspicious. Use specific numbers from the evidence.
Write as if explaining to a senior bank officer, not a data scientist.
Do not use technical ML terms. Start with the most serious finding."""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}]
        )
        explanation = message.content[0].text

        # Bonus: store in Mem0 for future learning
        try:
            from app.bonus.mem0_memory import learn_from_case
            learn_from_case(account_id, detectors_fired, score, explanation)
        except Exception:
            pass

        return explanation

    except Exception:
        return (f"Account {account_id} shows suspicious activity with risk score {score}/100. "
                "Multiple fraud patterns detected requiring immediate investigation.")
