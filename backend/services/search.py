import httpx # type: ignore
import asyncio
import os
from models import SearchResult, IBMResult

GOOGLE_API_KEY    = os.getenv("GOOGLE_API_KEY")
GOOGLE_SEARCH_CX  = os.getenv("GOOGLE_SEARCH_CX")
GOOGLE_SEARCH_URL = "https://www.googleapis.com/customsearch/v1"

# ── FACT-CHECKING SITES ───────────────────────────────────────────────────────
# Each has its own CX — create a separate Custom Search Engine per site,
# OR use the site: operator trick below (no extra CX needed)
FACT_CHECK_SITES = [
    "reuters.com",
    "bbc.com",
    "apnews.com",
    "factcheck.org",
    "snopes.com",
    "ndtv.com",
]


def build_query(ibm_result: IBMResult) -> str:
    """
    Builds a smart search query from IBM NLU results.
    Prioritizes entities (people, places, orgs) over generic keywords.
    """
    terms = (ibm_result.entities[:2] + ibm_result.keywords[:2])
    query = " ".join(terms)
    return query


async def search_single_site(
    client: httpx.AsyncClient,
    query: str,
    site: str
) -> list[SearchResult]:
    """
    Searches a single site by appending site: operator to the query.
    This way you only need ONE Custom Search Engine (set to search entire web
    or any single site — the site: operator does the filtering).
    """
    params = {
        "key": GOOGLE_API_KEY,
        "cx":  GOOGLE_SEARCH_CX,
        "q":   f"{query} site:{site}",  # ← the trick: site: operator
        "num": 2                         # 2 results per site × 6 sites = 12 total
    }

    try:
        response = await client.get(GOOGLE_SEARCH_URL, params=params)
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data.get("items", []):
            results.append(SearchResult(
                title=item.get("title", ""),
                link=item.get("link", ""),
                snippet=item.get("snippet", "")
            ))
        return results

    except Exception:
        # If one site fails, silently skip it — don't break the whole pipeline
        return []


async def search_evidence(ibm_result: IBMResult) -> list[SearchResult]:
    """
    Searches all FACT_CHECK_SITES in parallel using asyncio.gather.
    Merges and deduplicates results, returns top 6.
    """
    query = build_query(ibm_result)

    # Run all site searches concurrently (not sequentially)
    async with httpx.AsyncClient(timeout=10.0) as client:
        tasks = [
            search_single_site(client, query, site)
            for site in FACT_CHECK_SITES
        ]
        results_per_site = await asyncio.gather(*tasks)

    # Flatten all results into one list
    all_results = []
    seen_links = set()

    for site_results in results_per_site:
        for result in site_results:
            # Deduplicate by URL
            if result.link not in seen_links:
                seen_links.add(result.link)
                all_results.append(result)

    # Return top 6 results (enough context for Gemini without token bloat)
    return all_results[:6]