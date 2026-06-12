from bs4 import BeautifulSoup

from app.scrapers.base import BaseScraper, ScrapedJob, fetch_html, is_remote, title_matches

# NOTE: Indeed sits behind Cloudflare and routinely blocks/CAPTCHAs non-browser
# clients. This is a best-effort scrape of the public search results page and
# commonly returns zero results - it degrades gracefully (empty list) on failure.
SEARCH_URL = "https://www.indeed.com/jobs"


class IndeedScraper(BaseScraper):
    board_name = "Indeed"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        results: list[ScrapedJob] = []
        seen_urls: set[str] = set()

        for title in titles[:8]:
            html = await fetch_html(SEARCH_URL, params={"q": title, "l": "Remote", "remotejob": "032b3046-06a3-4876-8dfd-474eb5e7ed11"})
            if not html:
                continue

            soup = BeautifulSoup(html, "lxml")
            for card in soup.select("div.job_seen_beacon, td.resultContent"):
                title_el = card.select_one("h2.jobTitle span, h2.jobTitle a")
                company_el = card.select_one("span.companyName")
                location_el = card.select_one("div.companyLocation")
                link_el = card.select_one("a[href*='/rc/clk'], a[href*='/pagead'], a[id^='job_']")

                job_title = title_el.get_text(strip=True) if title_el else title
                company = company_el.get_text(strip=True) if company_el else "Unknown"
                location = location_el.get_text(strip=True) if location_el else "Remote"

                href = link_el.get("href", "") if link_el else ""
                if href.startswith("/"):
                    url = f"https://www.indeed.com{href}"
                else:
                    url = href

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
