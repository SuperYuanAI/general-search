from typing import List

from ddgs import DDGS

from search.base import SearchItem, WebSearchEngine


class GoogleSearchEngine(WebSearchEngine):
    def perform_search(
        self, query: str, num_results: int = 10, *args, **kwargs
    ) -> List[SearchItem]:
        """
        Google search engine.

        Uses ddgs as the backend since googlesearch-python relies on scraping
        Google HTML with CSS selectors that are no longer valid.
        """
        raw_results = DDGS().text(query, max_results=num_results)

        results = []
        for i, item in enumerate(raw_results):
            if isinstance(item, dict):
                results.append(
                    SearchItem(
                        title=item.get("title", f"Google Result {i + 1}"),
                        url=item.get("href", ""),
                        description=item.get("body", None),
                    )
                )
            else:
                results.append(
                    SearchItem(
                        title=f"Google Result {i + 1}",
                        url=str(item),
                        description=None,
                    )
                )

        return results
