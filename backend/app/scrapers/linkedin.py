from bs4 import BeautifulSoup

from app.scrapers.base import BaseScraper, ScrapedJob, fetch_html, is_remote, title_matches

# NOTE: LinkedIn aggressively rate-limits / blocks non-browser traffic and scraping
# its pages violates LinkedIn's Terms of Service. This is a best-effort integration
# against the public "guest" job search HTML, which LinkedIn may change or block at
# any time. On failure this scraper returns an empty list so other boards continue.
SEARCH_URL = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"


class LinkedInScraper(BaseScraper):
    board_name = "LinkedIn"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        results: list[ScrapedJob] = []
        seen_urls: set[str] = set()

        for title in titles[:8]:  # cap requests per run
            html = await fetch_html(
                SEARCH_URL,
                params={"keywords": title, "location": "Remote", "f_WT": "2", "start": 0},
            )
            if not html:
                continue

            soup = BeautifulSoup(html, "lxml")
            for card in soup.select("li"):
                anchor = card.select_one("a.base-card__full-link, a[href*='/jobs/view/']")
                if not anchor:
                    continue
                job_title_el = card.select_one("h3")
                company_el = card.select_one("h4")
                location_el = card.select_one("span.job-search-card__location")

                job_title = job_title_el.get_text(strip=True) if job_title_el else title
                company = company_el.get_text(strip=True) if company_el else "Unknown"
                location = location_el.get_text(strip=True) if location_el else "Remote"
                url = anchor.get("href", "").split("?")[0]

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
