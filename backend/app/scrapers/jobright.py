from bs4 import BeautifulSoup

from app.scrapers.base import BaseScraper, ScrapedJob, fetch_html, is_remote, title_matches

# NOTE: Jobright.ai is a JS-rendered SPA with most listings behind a login wall.
# Best-effort scrape of any server-rendered preview content; degrades to an empty
# list on failure.
SEARCH_URL = "https://jobright.ai/jobs/search"


class JobrightScraper(BaseScraper):
    board_name = "Jobright.ai"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        results: list[ScrapedJob] = []
        seen_urls: set[str] = set()

        for title in titles[:5]:
            html = await fetch_html(SEARCH_URL, params={"q": title, "remote": "true"})
            if not html:
                continue

            soup = BeautifulSoup(html, "lxml")
            for card in soup.select("div[class*='job-card'], a[href*='/jobs/info/']"):
                title_el = card.select_one("[class*='title']") or card
                company_el = card.select_one("[class*='company']")
                location_el = card.select_one("[class*='location']")
                link_el = card if card.name == "a" else card.select_one("a[href*='/jobs/info/']")

                if not link_el:
                    continue

                job_title = title_el.get_text(strip=True) if title_el else title
                company = company_el.get_text(strip=True) if company_el else "Unknown"
                location = location_el.get_text(strip=True) if location_el else "Remote"
                url = link_el.get("href", "")
                if url.startswith("/"):
                    url = f"https://jobright.ai{url}"

                if not url or url in seen_urls:
                    continue
                if not title_matches(job_title, titles):
                    continue
                if not is_remote(location, "remote"):
                    continue

                seen_urls.add(url)
                results.append(
                    ScrapedJob(
                        title=job_title,
                        company=company,
                        location=location,
                        url=url,
                        source_board=self.board_name,
                        remote_confirmed=True,
                    )
                )

        return results
