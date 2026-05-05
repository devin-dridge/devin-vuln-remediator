import os
import requests


def comment_on_issue(repo: str, issue_number: int, body: str) -> dict:
    """Comment on a GitHub issue.

    If GITHUB_TOKEN is not set, this becomes a no-op so local demos still work.
    """

    if os.getenv("DRY_RUN", "false").lower() == "true":
        return {"skipped": True, "reason": "DRY_RUN=true"}

    token = os.getenv("GITHUB_TOKEN")

    if not token:
        return {
            "skipped": True,
            "reason": "GITHUB_TOKEN not set",
        }

    url = f"https://api.github.com/repos/{repo}/issues/{issue_number}/comments"

    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
        json={"body": body},
        timeout=30,
    )

    response.raise_for_status()
    return {
        "skipped": False,
        "comment_url": response.json().get("html_url"),
    }
