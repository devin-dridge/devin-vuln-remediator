import os
import requests


def create_devin_session(prompt: str, repo: str, issue_number: int) -> dict:
    """Create a Devin session.

    Set DRY_RUN=true to test locally without calling Devin.
    """

    if os.getenv("DRY_RUN", "false").lower() == "true":
        return {
            "dry_run": True,
            "session_id": f"dry-run-{repo.replace('/', '-')}-{issue_number}",
            "session_url": "https://app.devin.ai/sessions/dry-run",
            "message": "DRY_RUN=true, Devin API was not called.",
        }

    api_key = os.environ["DEVIN_API_KEY"]
    org_id = os.environ["DEVIN_ORG_ID"]

    url = f"https://api.devin.ai/v3/organizations/{org_id}/sessions"

    payload = {
        "prompt": prompt,
        "tags": ["vulnerability-remediation", "github-issue", "take-home"],
    }

    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=30,
    )

    response.raise_for_status()
    return response.json()
