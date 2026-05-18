from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()

# ✅ Validate API key early
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY not found in .env")

tavily = TavilyClient(api_key=TAVILY_API_KEY)


@tool
def web_search(query: str) -> str:
    """Search the web for reliable information. Returns top results with title, URL, and snippet."""
    
    try:
        results = tavily.search(query=query, max_results=5)

        formatted = []
        for r in results.get("results", []):
            formatted.append(
                f"Title: {r.get('title')}\n"
                f"URL: {r.get('url')}\n"
                f"Snippet: {r.get('content', '')[:200]}"
            )

        return "\n\n---\n\n".join(formatted)

    except Exception as e:
        return f"Search failed: {str(e)}"


@tool
def scrape_url(url: str) -> str:
    """Extract readable text content from a URL."""
    
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        resp = requests.get(url, timeout=10, headers=headers)

        # ✅ Check status
        if resp.status_code != 200:
            return f"Failed to fetch page. Status code: {resp.status_code}"

        soup = BeautifulSoup(resp.text, "html.parser")

        # Remove unwanted elements
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)

        # ✅ Clean + validate content
        if len(text) < 100:
            return "Content too short or blocked. Try another source."

        return text[:3000]

    except requests.exceptions.Timeout:
        return "Request timed out."

    except Exception as e:
        return f"Scraping failed: {str(e)}" 

#print(scrape_url.invoke("https://www.aljazeera.com/news/2026/4/19/iran-war-10-frequently-used-words-and-their-meanings"))        