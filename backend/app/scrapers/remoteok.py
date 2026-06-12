from datetime import datetime, timezone

import httpx

from app.scrapers.base import BaseScraper, ScrapedJob, is_remote, parse_salary, title_matches

API_URL = "https://remoteok.com/api"


class RemoteOKScraper(BaseScraper):
    board_name = "RemoteOK"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        headers = {"User-Agent": "Mozilla/5.0 (TalentFlow job search tool)"}
        async with httpx.AsyncClient(timeout=20, headers=headers) as client:
            resp = await client.get(API_URL)
            resp.raise_for_status()
            data = resp.json()

        results: list[ScrapedJob] = []
        for item in data:
            if not isinstance(item, dict) or "position" not in item:
                continue  # first element is metadata, skip it

            job_title = item.get("position", "")
            if not title_matches(job_title, titles):
                continue

            location = item.get("location") or "Remote"
            tags = " ".join(item.get("tags") or [])
            if not is_remote(location, tags, "remote"):
                continue

            salary_min = item.get("salary_min")
            salary_max = item.get("salary_max")
            salary_raw = "Not Listed"
            if salary_min or salary_max:
                salary_raw = f"${salary_min or 0:,.0f} - ${salary_max or 0:,.0f}"
            else:
                salary_min, salary_max, salary_raw = parse_salary("")

            date_posted = None
            epoch = item.get("epoch")
            if epoch:
                date_posted = datetime.fromtimestamp(epoch, tz=timezone.utc)

            url = item.get("url") or f"https://remoteok.com/remote-jobs/{item.get('id')}"

            results.append(
                ScrapedJob(
                    title=job_title,
                    company=item.get("company", "Unknown"),
                    location=location,
                    url=url,
                    source_board=self.board_name,
                    salary_min=salary_min,
                    salary_max=salary_max,
                    salary_raw=salary_raw,
                    description=item.get("description", ""),
                    date_posted=date_posted,
                    remote_confirmed=True,
                )
            )

        return results
