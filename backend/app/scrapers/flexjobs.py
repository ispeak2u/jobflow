from bs4 import BeautifulSoup

from app.scrapers.base import BaseScraper, ScrapedJob, fetch_html, is_remote, title_matches

# NOTE: FlexJobs gates most listing details behind a paid subscription - only a
# limited preview of job cards is publicly visible. Best-effort scrape of that
# preview; degrades to an empty list on failure.
SEARCH_URL = "https://www.flexjobs.com/search"


class FlexJobsScraper(BaseScraper):
    board_name = "FlexJobs"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        results: list[ScrapedJob] = []
        seen_urls: set[str] = set()

        for title in titles[:5]:
            html = await fetch_html(SEARCH_URL, params={"search": title, "location": "remote"})
            if not html:
                continue

            soup = BeautifulSoup(html, "lxml")
            for card in soup.select("div[class*='job-card'], li[class*='job']"):
                title_el = card.select_one("a[class*='job-title'], h3 a, [class*='title'] a")
                company_el = card.select_one("[class*='company']")
                location_el = card.select_one("[class*='location']")

                if not title_el:
                    continue

                job_title = title_el.get_text(strip=True)
                company = company_el.get_text(strip=True) if company_el else "Unknown"
                location = location_el.get_text(strip=True) if location_el else "Remote"
                url = title_el.get("href", "")
                if url.startswith("/"):
                    url = f"https://www.flexjobs.com{url}"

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
