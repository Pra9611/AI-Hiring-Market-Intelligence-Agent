import requests
from langchain_core.tools import tool

from config import (
    ADZUNA_APP_ID,
    ADZUNA_APP_KEY,
    REQUEST_TIMEOUT,
)

from models.schemas import JobPosting


@tool
def search_jobs(
    title: str,
    location: str,
    country_code: str = "in",
    max_days_old: int = 30,
    target_postings: int = 100,
) -> dict:
    """Search real job postings using the Adzuna API."""

    jobs = []
    seen_ids = set()

    country_code = country_code.lower().strip()
    target_postings = max(1, min(target_postings, 100))

    currencies = {
        "in": "INR",
        "gb": "GBP",
        "us": "USD",
        "ca": "CAD",
        "au": "AUD",
        "de": "EUR",
        "fr": "EUR",
    }

    reported_count = 0

    for page in range(1, 6):

        url = (
            "https://api.adzuna.com/v1/api/jobs/"
            f"{country_code}/search/{page}"
        )

        params = {
            "app_id": ADZUNA_APP_ID,
            "app_key": ADZUNA_APP_KEY,
            "what": title,
            "where": location,
            "results_per_page": 20,
            "max_days_old": max_days_old,
        }

        try:
            response = requests.get(
                url,
                params=params,
                timeout=REQUEST_TIMEOUT,
            )

            if response.status_code != 200:
                return {
                    "status": "error",
                    "error": f"API error: {response.status_code}",
                    "postings": jobs,
                    "total": len(jobs),
                }

            data = response.json()

            reported_count = data.get("count", 0)
            results = data.get("results", [])

            if not results:
                break

            for item in results:

                job_id = str(item.get("id", ""))

                if not job_id or job_id in seen_ids:
                    continue

                seen_ids.add(job_id)

                job = JobPosting(
                    job_id=job_id,
                    title=item.get("title", ""),
                    company=item.get(
                        "company", {}
                    ).get("display_name", ""),
                    location=item.get(
                        "location", {}
                    ).get("display_name", ""),
                    description=item.get("description", ""),
                    salary_min=item.get("salary_min"),
                    salary_max=item.get("salary_max"),
                    salary_currency=currencies.get(country_code),
                    salary_period="annual",
                    salary_is_predicted=str(
                        item.get("salary_is_predicted", "0")
                    ).lower() in ("1", "true"),
                    created=item.get("created", ""),
                    url=item.get("redirect_url", ""),
                )

                jobs.append(job.model_dump())

                if len(jobs) >= target_postings:
                    break

            if len(jobs) >= target_postings:
                break

        except requests.RequestException:
            return {
                "status": "error",
                "error": "Job API connection failed.",
                "postings": jobs,
                "total": len(jobs),
            }

    return {
        "status": "success",
        "title": title,
        "location": location,
        "reported_count": reported_count,
        "total": len(jobs),
        "postings": jobs,
    }