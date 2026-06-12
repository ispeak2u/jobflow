from datetime import datetime, timezone

import httpx

from app.scrapers.base import BaseScraper, ScrapedJob, is_remote, title_matches

# Starter list of company slugs (api.lever.co/v1/postings/<slug>?mode=json).
# Add more slugs here as you discover companies you're interested in -
# find a company's slug from their careers page URL: jobs.lever.co/<slug>
COMPANY_SLUGS = [
    "netflix",
    "shopify",
    "figma",
    "plaid",
    "brex",
    "rippling",
    "scaleai",
    "lever",
    "carta",
    "attentive",
    "ramp",
    "vercel",
]


class LeverScraper(BaseScraper):
    board_name = "Lever"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        headers = {"User-Agent": "Mozilla/5.0 (TalentFlow job search tool)"}
        results: list[ScrapedJob] = []

        async with httpx.AsyncClient(timeout=20, headers=headers) as client:
            for slug in COMPANY_SLUGS:
                try:
                    resp = await client.get(
                        f"https://api.lever.co/v1/postings/{slug}",
                        params={"mode": "json"},
                    )
                    resp.raise_for_status()
                except httpx.HTTPError:
                    continue

                postings = resp.json()
                if not isinstance(postings, list):
                    continue

                for posting in postings:
                    job_title = posting.get("text", "")
                    if not title_matches(job_title, titles):
                        continue

                    categories = posting.get("categories", {}) or {}
                    location = categories.get("location", "") or ""
                    description = posting.get("descriptionPlain", "") or ""
                    workplace_type = posting.get("workplaceType", "") or ""

                    if not is_remote(location, description, workplace_type):
                        continue

                    date_posted: datetime | None = None
                    created_at = posting.get("createdAt")
                    if created_at:
                        try:
                            date_posted = datetime.fromtimestamp(created_at / 1000, tz=timezone.utc)
                        except (TypeError, ValueError, OSError):
                            date_posted = None

                    results.append(
                        ScrapedJob(
                            title=job_title,
                            company=slug.capitalize(),
                            location=location or "Remote",
                            url=posting.get("hostedUrl", ""),
                            source_board=self.board_name,
                            description=description,
                            date_posted=date_posted,
                            remote_confirmed=True,
                        )
                    )

        return results
