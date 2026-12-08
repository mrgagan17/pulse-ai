import json
from google import genai
from google.genai import types
from ddgs import DDGS

MODELS_TO_TRY = [
    "gemini-4-hydrogen",
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
]


def _call_gemini_with_fallback(client: genai.Client, contents: str, config: types.GenerateContentConfig):
    """Calls Gemini and automatically falls back to another model on 503 overload."""
    last_error = None
    for model_name in MODELS_TO_TRY:
        try:
            return client.models.generate_content(
                model=model_name,
                contents=contents,
                config=config,
            )
        except Exception as e:
            last_error = e
            if "503" in str(e) or "UNAVAILABLE" in str(e):
                continue
            raise e
    raise RuntimeError(f"All models are currently busy (503). Details: {last_error}")


def fetch_news_feed(topic: str, api_key: str) -> dict:
    """
    Fetches live news articles with images, then uses Gemini to create
    a daily briefing and categorize each story.
    """
    query = "AI artificial intelligence news" if topic == "All topic hubs" else f"{topic} AI news"

    with DDGS() as ddgs:
        raw_results = list(ddgs.news(query, max_results=9))

    if not raw_results:
        return {"briefing": "No recent stories found for this topic.", "stories": []}

    # Prepare clean article list
    articles = []
    for i, r in enumerate(raw_results):
        articles.append({
            "id": i,
            "title": r.get("title", "Untitled Story"),
            "body": r.get("body", ""),
            "url": r.get("url", "#"),
            "source": r.get("source", "Verified Source"),
            "date": r.get("date", "")[:10],
            "image": r.get("image") or "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800&q=80",
            "category": "INDUSTRY",
        })

    # Ask Gemini to write a crisp briefing and assign categories
    client = genai.Client(api_key=api_key)
    headlines_text = "\n".join([f"{a['id']}: {a['title']} — {a['body'][:150]}" for a in articles])

    prompt = f"""
    You are an editor for a clean, no-hype AI news portal.
    Based on these live headlines for '{topic}':
    {headlines_text}

    Return ONLY valid JSON with this exact structure:
    {{
        "briefing": "A crisp 2-3 sentence executive summary of what matters most right now.",
        "categories": {{"0": "SECURITY", "1": "POLICY"}}
    }}
    Allowed categories: INDUSTRY, SECURITY, POLICY, PRODUCT, RESEARCH.
    """

    try:
        response = _call_gemini_with_fallback(
            client,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2,
            ),
        )
        data = json.loads(response.text)
        briefing = data.get("briefing", "Here are the latest verified stories.")
        cat_map = data.get("categories", {})
        for a in articles:
            a["category"] = cat_map.get(str(a["id"]), "INDUSTRY").upper()
    except Exception:
        # Graceful fallback if JSON parsing fails
        briefing = f"Showing the latest {len(articles)} live stories for **{topic}**."

    return {"briefing": briefing, "stories": articles}


def ask_research_agent(question: str, api_key: str) -> str:
    """Powers the 'Ask Agent' bar with live web search tool calling."""
    def search_web(query: str) -> str:
        """Searches the live web for up-to-date answers."""
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=4))
        return "\n".join([f"- {r['title']} ({r['href']}): {r['body']}" for r in results])

    client = genai.Client(api_key=api_key)
    response = _call_gemini_with_fallback(
        client,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction="You are a concise, accurate AI tutor and news researcher. Use search_web for current facts and cite sources with Markdown links.",
            tools=[search_web],
            temperature=0.3,
        ),
    )
    return response.text or "I couldn't generate an answer right now."