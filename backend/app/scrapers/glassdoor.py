from bs4 import BeautifulSoup

from app.scrapers.base import BaseScraper, ScrapedJob, fetch_html, is_remote, title_matches

# NOTE: Glassdoor requires a logged-in session for full search results and
# aggressively blocks scrapers. Best-effort scrape of the public search page;
# degrades to an empty list on failure.
SEARCH_URL = "https://www.glassdoor.com/Job/remote-{query}-jobs-SRCH_KO0,7.htm"


class GlassdoorScraper(BaseScraper):
    board_name = "Glassdoor"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        results: list[ScrapedJob] = []
        seen_urls: set[str] = set()

        for title in titles[:5]:
            slug = title.lower().replace(" ", "-")
            html = await fetch_html(SEARCH_URL.format(query=slug))
            if not html:
                continue

            soup = BeautifulSoup(html, "lxml")
            for card in soup.select("li[class*='JobsList_jobListItem'], div[class*='job-search-card']"):
                title_el = card.select_one("[class*='JobCard_jobTitle'], a[class*='jobTitle']")
                company_el = card.select_one("[class*='EmployerProfile_compactEmployerName']")
                location_el = card.select_one("[class*='location']")
                link_el = card.select_one("a[href*='/job-listing/']") or title_el

                if not title_el or not link_el:
                    continue

                job_title = title_el.get_text(strip=True)
                company = company_el.get_text(strip=True) if company_el else "Unknown"
                location = location_el.get_text(strip=True) if location_el else "Remote"
                url = link_el.get("href", "")
                if url.startswith("/"):
                    url = f"https://www.glassdoor.com{url}"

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
