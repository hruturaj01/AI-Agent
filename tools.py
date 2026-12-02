import urllib.parse
from datetime import datetime
import requests
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool

@tool
def save_tool(data: str, filename: str = "research_output.txt") -> str:
    """Saves structured research data to a text file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted_text = f"--- Research Output ---\nTimestamp: {timestamp}\n\n{data}\n\n"

    with open(filename, "a", encoding="utf-8") as f:
        f.write(formatted_text)

    return f"Data successfully saved to {filename}"

_search = DuckDuckGoSearchRun()

@tool
def search_tool(query: str) -> str:
    """Search the web for information."""
    try:
        return _search.run(query)
    except Exception as e:
        return f"Web search error: {e}"

@tool
def wiki_tool(query: str) -> str:
    """Search Wikipedia for summaries and background information."""
    headers = {"User-Agent": "ResearchAgent/1.0 (contact@example.com)"}
    try:
        # Search for the closest matching Wikipedia article title
        search_url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": 1,
        }
        res = requests.get(search_url, params=params, headers=headers, timeout=10).json()
        results = res.get("query", {}).get("search", [])
        if not results:
            return f"No Wikipedia results found for '{query}'."

        title = urllib.parse.quote(results[0]["title"].replace(" ", "_"))
        summary_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
        summary_res = requests.get(summary_url, headers=headers, timeout=10).json()
        return summary_res.get("extract", f"No summary available for '{query}'.")
    except Exception as e:
        return f"Wikipedia lookup failed: {e}"