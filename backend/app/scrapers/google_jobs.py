import re
from urllib.parse import quote_plus, parse_qs, urlparse

import httpx
from bs4 import BeautifulSoup

from app.scrapers.base import BaseScraper, ScrapedJob, is_remote, title_matches

SEARCH_URL = "https://www.google.com/search"

# Google's HTML search results are heavily anti-bot protected and frequently change
# markup / serve CAPTCHAs to non-browser clients. This scraper is best-effort: it
# extracts outbound links from job-board domains for the given titles and degrades
# to an empty result set if Google blocks the request.
JOB_BOARD_DOMAINS = ["greenhouse.io", "lever.co", "remoteok.com", "weworkremotely.com"]


def _extract_links(html: str) -> list[tuple[str, str]]:
    soup = BeautifulSoup(html, "lxml")
    links: list[tuple[str, str]] = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.startswith("/url?q="):
            target = parse_qs(urlparse(href).query).get("q", [""])[0]
        elif href.startswith("http"):
            target = href
        else:
            continue
        if any(domain in target for domain in JOB_BOARD_DOMAINS):
            text = a.get_text(" ", strip=True)
            links.append((target, text))
    return links


class GoogleJobsScraper(BaseScraper):
    board_name = "Google Jobs"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
            )
        }
        results: list[ScrapedJob] = []
        seen_urls: set[str] = set()

        async with httpx.AsyncClient(timeout=20, headers=headers) as client:
            for title in titles[:6]:  # cap queries to avoid hammering Google
                query = quote_plus(f'"{title}" remote jobs (site:greenhouse.io OR site:lever.co)')
                try:
                    resp = await client.get(SEARCH_URL, params={"q": query, "num": 20})
                    resp.raise_for_status()
                except httpx.HTTPError:
                    continue

                for url, text in _extract_links(resp.text):
                    if url in seen_urls:
                        continue
                    if not title_matches(text or title, titles):
                        # fall back to the searched title since result text may be sparse
                        if title.lower() not in text.lower():
                            continue
                    if not is_remote(text, "remote", title):
                        continue

                    seen_urls.add(url)
                    company_match = re.search(r"https?://(?:[\w-]+\.)?([\w-]+)\.(?:greenhouse\.io|lever\.co)", url)
                    company = company_match.group(1).capitalize() if company_match else "Unknown"

                    results.append(
                        ScrapedJob(
                            title=text or title,
                            company=company,
                            location="Remote",
                            url=url,
                            source_board=self.board_name,
                            description="",
                            remote_confirmed=True,
                        )
                    )

        return results
