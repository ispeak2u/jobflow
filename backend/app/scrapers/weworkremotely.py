from datetime import datetime
from email.utils import parsedate_to_datetime

import feedparser
import httpx

from app.scrapers.base import BaseScraper, ScrapedJob, is_remote, title_matches

FEED_URLS = [
    "https://weworkremotely.com/categories/remote-management-and-finance-jobs.rss",
    "https://weworkremotely.com/categories/remote-customer-support-jobs.rss",
    "https://weworkremotely.com/categories/remote-sales-and-marketing-jobs.rss",
    "https://weworkremotely.com/remote-jobs.rss",
]


class WeWorkRemotelyScraper(BaseScraper):
    board_name = "We Work Remotely"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        headers = {"User-Agent": "Mozilla/5.0 (TalentFlow job search tool)"}
        results: list[ScrapedJob] = []
        seen_urls: set[str] = set()

        async with httpx.AsyncClient(timeout=20, headers=headers) as client:
            for feed_url in FEED_URLS:
                try:
                    resp = await client.get(feed_url)
                    resp.raise_for_status()
                except httpx.HTTPError:
                    continue

                feed = feedparser.parse(resp.text)
                for entry in feed.entries:
                    raw_title = entry.get("title", "")
                    # WWR titles are typically "Company: Job Title"
                    if ":" in raw_title:
                        company, job_title = raw_title.split(":", 1)
                        company, job_title = company.strip(), job_title.strip()
                    else:
                        company, job_title = "Unknown", raw_title.strip()

                    if not title_matches(job_title, titles):
                        continue

                    url = entry.get("link", "")
                    if url in seen_urls:
                        continue

                    description = entry.get("summary", "")
                    region = ""
                    if hasattr(entry, "tags"):
                        region = " ".join(t.get("term", "") for t in entry.tags)

                    if not is_remote(description, region, "remote"):
                        continue

                    date_posted: datetime | None = None
                    if entry.get("published"):
                        try:
                            date_posted = parsedate_to_datetime(entry.published)
                        except (TypeError, ValueError):
                            date_posted = None

                    seen_urls.add(url)
                    results.append(
                        ScrapedJob(
                            title=job_title,
                            company=company,
                            location="Remote",
                            url=url,
                            source_board=self.board_name,
                            description=description,
                            date_posted=date_posted,
                            remote_confirmed=True,
                        )
                    )

        return results
