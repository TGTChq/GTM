from fetch_replay_sample import remote_jobs


def test_remote_sample_keeps_distinct_ids_and_skips_non_remote_or_foreign_rows():
    job = {
        "id": 1, "title": "Analyst", "organization": "Example",
        "url": "https://example.org/jobs?id=1", "country": "US", "remote": True,
        "description_text": "Remote within the US", "salary": None,
    }
    rows = remote_jobs({"jobs": [
        job, job, dict(job, id=2, url="https://example.org/jobs?id=2",
                       salary={"min": 0, "max": 1200, "currency": "USD", "period": "WEEK"}),
        dict(job, id=3, remote=None), dict(job, id=4, remote=False),
        dict(job, id=5, country="CA"),
    ]})
    assert len(rows) == 2
    assert rows[0]["job_id"] != rows[1]["job_id"]
    assert rows[0]["job_apply_link"] == job["url"]
    assert rows[0]["job_is_remote"] is True
    assert rows[0]["employer_website"] == ""
    assert rows[0]["_matched_role"]
    assert rows[0]["_role_relevance_status"]
    assert rows[1]["job_min_salary"] is None
    assert rows[1]["job_max_salary"] == 1200
    assert rows[1]["job_salary_period"] == "WEEK"
