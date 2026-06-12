import re
from dataclasses import dataclass
from datetime import datetime

import httpx

DESKTOP_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


async def fetch_html(url: str, params: dict | None = None, extra_headers: dict | None = None) -> str | None:
    """Best-effort GET returning HTML text, or None if the request fails / is blocked."""
    headers = {
        "User-Agent": DESKTOP_USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        **(extra_headers or {}),
    }
    try:
        async with httpx.AsyncClient(timeout=20, headers=headers, follow_redirects=True) as client:
            resp = await client.get(url, params=params)
            if resp.status_code >= 400:
                return None
            return resp.text
    except httpx.HTTPError:
        return None


@dataclass
class ScrapedJob:
    title: str
    company: str
    location: str
    url: str
    source_board: str
    salary_min: float | None = None
    salary_max: float | None = None
    salary_raw: str = "Not Listed"
    description: str = ""
    date_posted: datetime | None = None
    remote_confirmed: bool = True


class BaseScraper:
    board_name: str = "unknown"

    async def search(self, titles: list[str]) -> list[ScrapedJob]:
        raise NotImplementedError


REMOTE_HINTS = [
    "remote",
    "100% remote",
    "work from home",
    "wfh",
    "distributed",
    "anywhere",
    "worldwide",
    "fully remote",
]

NON_REMOTE_HINTS = [
    "hybrid",
    "on-site",
    "onsite",
    "on site",
    "in office",
    "in-office",
    "relocation required",
    "must relocate",
    "must be located in",
    "in-person",
]


def is_remote(*texts: str) -> bool:
    """Heuristic: confirm remote-only postings, filtering out hybrid/onsite/relocation."""
    combined = " ".join(t.lower() for t in texts if t)
    if any(hint in combined for hint in NON_REMOTE_HINTS):
        return False
    return any(hint in combined for hint in REMOTE_HINTS)


def title_matches(job_title: str, target_titles: list[str]) -> bool:
    job_title_l = job_title.lower()
    for target in target_titles:
        words = [w for w in re.split(r"\s+", target.lower()) if len(w) > 2]
        if not words:
            continue
        if all(w in job_title_l for w in words):
            return True
        # also match if the full target phrase appears
        if target.lower() in job_title_l:
            return True
    return False


def parse_salary(text: str) -> tuple[float | None, float | None, str]:
    """Best-effort salary range parser. Returns (min, max, raw)."""
    if not text:
        return None, None, "Not Listed"
    raw = text.strip()
    values: list[float] = []
    for n in re.findall(r"\$?\s*([\d,]+(?:\.\d+)?)([kK])?", raw):
        amount_str, suffix = n
        if not amount_str:
            continue
        amount = float(amount_str.replace(",", ""))
        if suffix:
            amount *= 1000
        values.append(amount)
    if not values:
        return None, None, raw or "Not Listed"
    if len(values) == 1:
        return values[0], values[0], raw
    return min(values), max(values), raw
