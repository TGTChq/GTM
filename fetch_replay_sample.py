"""Prepare one local input for run_filter_replay.py without JSearch credentials."""

import argparse
import json
from pathlib import Path

import requests

from free_job_sources import _canonical_job
from multi_source_acquisition import _classify


def remote_jobs(page: dict) -> list[dict]:
    if not isinstance(page.get("jobs"), list):
        raise ValueError("Missing sample jobs")
    jobs = {}
    for job in page["jobs"]:
        if job.get("country") != "US" or job.get("remote") is not True:
            continue
        if not all(job.get(k) for k in ("id", "title", "organization", "url")):
            continue
        pay = job.get("salary") or {}
        posting = _canonical_job(
            source="thejobsapi_sample",
            source_name="The Jobs API (US sample)",
            source_home="https://thejobsapi.com/",
            source_id=job["id"],
            title=job["title"],
            company=job["organization"],
            url=job["url"],
            description=job.get("description_text"),
            location=", ".join(p["label"] for p in job.get("locations") or [] if p.get("label")),
            country="US",
            posted_at=job.get("posted_at"),
            expires_at=job.get("valid_through"),
            employment_type=next(iter(job.get("employment_types") or []), ""),
            salary_min=pay.get("min") or None,
            salary_max=pay.get("max"),
            salary_currency=pay.get("currency"),
            salary_period=pay.get("period"),
        )
        jobs[job["id"]] = _classify(posting)
    return list(jobs.values())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New JSON file for offline replay")
    args = parser.parse_args()
    response = requests.get(
        "https://api.thejobsapi.com/v1/demo/jobs",
        params={"remote": "true", "limit": 100},
        timeout=20,
    )
    response.raise_for_status()
    page = response.json()
    jobs = remote_jobs(page)
    if not jobs:
        parser.error("No remote US jobs in this sample")
    try:
        with args.output.open("x", encoding="utf-8") as output:
            json.dump({"sample": page["sample"], "jobs": jobs}, output)
    except FileExistsError:
        parser.error(f"{args.output} already exists, choose a new path")
    print(f"Saved {len(jobs)} remote postings from a sample of {page['sample']['size']} US jobs")


if __name__ == "__main__":
    main()
