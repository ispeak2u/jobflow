from bs4 import BeautifulSoup

from app.scrapers.base import BaseScraper, ScrapedJob, fetch_html, is_remote, title_matches

# NOTE: ZipRecruiter frequently returns 403s to non-browser clients. Best-effort
# scrape of the public search page; degrades to an empty list on failure.
SEARCH_URL = "https://www.ziprecruiter.com/jobs-search"


class ZipRecruiterScraper(BaseScraper):
    board_name = "ZipRecruiter"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        results: list[ScrapedJob] = []
        seen_urls: set[str] = set()

        for title in titles[:8]:
            html = await fetch_html(SEARCH_URL, params={"search": title, "location": "Remote", "refine_by_employment": "employment_type:all"})
            if not html:
                continue

            soup = BeautifulSoup(html, "lxml")
            for card in soup.select("article, div.job_content, div[class*='job_result']"):
                title_el = card.select_one("h2, a.job_link, [class*='title']")
                company_el = card.select_one("[class*='company'], a[class*='hiring']")
                location_el = card.select_one("[class*='location']")
                link_el = card.select_one("a[href*='/jobs/'], a.job_link")

                if not title_el or not link_el:
                    continue

                job_title = title_el.get_text(strip=True)
                company = company_el.get_text(strip=True) if company_el else "Unknown"
                location = location_el.get_text(strip=True) if location_el else "Remote"
                url = link_el.get("href", "")
                if url.startswith("/"):
                    url = f"https://www.ziprecruiter.com{url}"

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
