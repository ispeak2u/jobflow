from datetime import datetime

import httpx

from app.scrapers.base import BaseScraper, ScrapedJob, is_remote, title_matches

# Starter list of company board tokens (boards-api.greenhouse.io/v1/boards/<token>/jobs).
# Add more tokens here as you discover companies you're interested in -
# find a company's token from their careers page URL: boards.greenhouse.io/<token>
BOARD_TOKENS = [
    "stripe",
    "airbnb",
    "doordash",
    "robinhood",
    "coinbase",
    "gitlab",
    "elastic",
    "github",
    "automattic",
    "reddit",
    "notion",
    "discord",
    "twitch",
    "okta",
    "asana",
]


class GreenhouseScraper(BaseScraper):
    board_name = "Greenhouse"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        headers = {"User-Agent": "Mozilla/5.0 (TalentFlow job search tool)"}
        results: list[ScrapedJob] = []

        async with httpx.AsyncClient(timeout=20, headers=headers) as client:
            for token in BOARD_TOKENS:
                try:
                    resp = await client.get(
                        f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs",
                        params={"content": "true"},
                    )
                    resp.raise_for_status()
                except httpx.HTTPError:
                    continue

                data = resp.json()
                for job in data.get("jobs", []):
                    job_title = job.get("title", "")
                    if not title_matches(job_title, titles):
                        continue

                    location = (job.get("location") or {}).get("name", "")
                    description = job.get("content", "")
                    if not is_remote(location, description):
                        continue

                    date_posted: datetime | None = None
                    updated_at = job.get("updated_at")
                    if updated_at:
                        try:
                            date_posted = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
                        except ValueError:
                            date_posted = None

                    results.append(
                        ScrapedJob(
                            title=job_title,
                            company=token.capitalize(),
                            location=location or "Remote",
                            url=job.get("absolute_url", ""),
                            source_board=self.board_name,
                            description=description,
                            date_posted=date_posted,
                            remote_confirmed=True,
                        )
                    )

        return results
