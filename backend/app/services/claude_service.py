import json
import re
from collections.abc import AsyncGenerator

from anthropic import AsyncAnthropic

from app.config import settings

TITLE_EXPANSION_PROMPT = """Given these job titles:
{titles}

Generate a comprehensive list of similar, related, and alternative titles that a job \
board might use for the same type of role. Include variations in seniority, naming \
conventions, and industry-specific terminology (e.g. Recruiter, Senior Recruiter, \
Technical Recruiter, HR Recruiter, Corporate Recruiter, Executive Recruiter, Talent \
Scout, Talent Partner, People Operations Recruiter, Recruitment Consultant, Staffing \
Consultant, HR Generalist with recruiting focus, University Recruiter, Campus \
Recruiter, Contract Recruiter, Freelance Recruiter, etc).

Respond with ONLY a JSON array of strings, no markdown, no commentary. Do not repeat \
the original titles unless they are also natural variations."""


def _client() -> AsyncAnthropic:
    return AsyncAnthropic(api_key=settings.anthropic_api_key)


async def stream_title_expansion(seed_titles: list[str]) -> AsyncGenerator[str, None]:
    """Yields raw text chunks from Claude as the title expansion is generated."""
    if not settings.anthropic_api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set in backend/.env")

    prompt = TITLE_EXPANSION_PROMPT.format(titles="\n".join(f"- {t}" for t in seed_titles))

    async with _client().messages.stream(
        model=settings.anthropic_model,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        async for text in stream.text_stream:
            yield text


def parse_titles_json(raw_text: str) -> list[str]:
    """Extract a JSON array of strings from Claude's (possibly fenced) response."""
    text = raw_text.strip()
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        text = match.group(0)
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return []
    return [str(item).strip() for item in parsed if str(item).strip()]


async def expand_titles(seed_titles: list[str]) -> list[str]:
    """Non-streaming convenience wrapper: collects the full response and parses it."""
    chunks: list[str] = []
    async for chunk in stream_title_expansion(seed_titles):
        chunks.append(chunk)
    return parse_titles_json("".join(chunks))
