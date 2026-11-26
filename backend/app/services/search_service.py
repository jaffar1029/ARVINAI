"""
Search service for retrieving information from the web.
"""

from duckduckgo_search import DDGS
from app.utils.logger import logger
import asyncio

class SearchService:
    """Service for performing web searches."""

    def __init__(self):
        self.ddgs = DDGS()

    async def search(self, query: str, max_results: int = 5) -> list[dict]:
        """
        Perform a web search.

        Args:
            query: Search query
            max_results: Maximum number of results to return

        Returns:
            List of dictionaries containing title, href, and body
        """
        try:
            logger.info(f"Searching web for: {query}")
            
            # Try different backends in order
            backends = ["api", "html", "lite"]
            
            for backend in backends:
                try:
                    # DDGS is synchronous, so run in thread pool
                    results = await asyncio.to_thread(
                        lambda: list(self.ddgs.text(query, max_results=max_results, backend=backend))
                    )
                    if results:
                        return results
                except Exception as e:
                    logger.warning(f"Search failed with backend '{backend}': {e}")
                    continue
            
            logger.error(f"All search backends failed for '{query}'")
            return self._search_wikipedia_fallback(query)
        except Exception as e:
            logger.error(f"Search error for '{query}': {e}")
            return self._search_wikipedia_fallback(query)

    def _search_wikipedia_fallback(self, query: str) -> list[dict]:
        """Fallback to Wikipedia search for real data."""
        try:
            import wikipedia
            logger.info(f"Attempting Wikipedia fallback for: {query}")
            
            results = []
            # Search for titles
            titles = wikipedia.search(query, results=3)
            
            for title in titles:
                try:
                    page = wikipedia.page(title, auto_suggest=False)
                    results.append({
                        "title": page.title,
                        "href": page.url,
                        "body": page.summary[:200] + "..."
                    })
                except Exception as ex:
                    logger.warning(f"Error fetching wiki page {title}: {ex}")
                    continue
            
            return results
        except Exception as e:
            logger.error(f"Wikipedia fallback failed: {e}")
            return []

    async def search_job_requirements(self, role: str) -> str:
        """
        Search for job requirements for a specific role.
        """
        query = f"{role} job requirements skills responsibilities linkedin"
        results = await self.search(query, max_results=5)
        
        summary = "\n".join([f"- {r['title']}: {r['body']}" for r in results])
        return summary

search_service = SearchService()
