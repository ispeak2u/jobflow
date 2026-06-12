import csv
import io

from app.models import Application

CSV_HEADERS = [
    "Job Title",
    "Company",
    "Source",
    "Date Applied",
    "How Applied",
    "Salary Range",
    "Status",
    "Notes",
    "Link",
    "Screenshot",
]


def applications_to_csv(applications: list[Application]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(CSV_HEADERS)
    for app in applications:
        job = app.job
        writer.writerow([
            job.title if job else "",
            job.company if job else "",
            job.source_board if job else "",
            app.date_applied.strftime("%Y-%m-%d") if app.date_applied else "",
            app.method,
            app.salary_range_applied,
            app.status,
            app.notes,
            job.url if job else "",
            app.screenshot_path or "",
        ])
    return buffer.getvalue()
