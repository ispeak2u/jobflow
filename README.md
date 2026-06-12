# TalentFlow

A local, single-user job search command center for Talent Acquisition professionals — scrape remote TA/recruiting roles across a dozen job boards, triage them, auto-apply with Playwright, and track every application through to offer.

See [docs/README.md](docs/README.md) for the full project README (setup, features, architecture, roadmap).

## Quick start

```bash
# Backend
cd backend
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
copy ..\.env.example .env   # then edit .env with your ANTHROPIC_API_KEY
uvicorn app.main:app --reload

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

## Create Desktop Shortcut (Windows)
After installing dependencies, run this once in PowerShell:

python scripts/generate_icon.py
powershell -ExecutionPolicy Bypass -File scripts/create_shortcut.ps1

A TalentFlow icon will appear on your Desktop.
Double-click it anytime to launch the app.

To stop the app double-click stop_talentflow.bat in the scripts folder
or simply close the two terminal windows that open.
