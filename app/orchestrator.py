import os
from app.devin_client import create_devin_session
from app.github_client import comment_on_issue
from app.metrics import record_task

REMEDIATION_LABEL = "devin-remediate"


def handle_github_issue_event(payload: dict) -> dict:
    """Handle GitHub issue labeled events.

    Expected event:
    - issues.labeled
    - label name == devin-remediate
    """

    action = payload.get("action")
    label_name = payload.get("label", {}).get("name")

    if action != "labeled" or label_name != REMEDIATION_LABEL:
        return {
            "ignored": True,
            "reason": f"Expected issue labeled '{REMEDIATION_LABEL}', got action={action}, label={label_name}",
        }

    issue = payload["issue"]
    repo = payload["repository"]["full_name"]

    issue_number = issue["number"]
    issue_title = issue["title"]
    issue_body = issue.get("body") or ""
    issue_url = issue["html_url"]

    prompt = build_devin_prompt(
        repo=repo,
        issue_number=issue_number,
        issue_title=issue_title,
        issue_body=issue_body,
        issue_url=issue_url,
    )

    devin_response = create_devin_session(prompt=prompt, repo=repo, issue_number=issue_number)

    session_id = devin_response.get("session_id") or devin_response.get("id") or "unknown"
    session_url = devin_response.get("url") or devin_response.get("session_url")
    status = "session_created" if not devin_response.get("dry_run") else "dry_run"

    record_task(
        issue_number=issue_number,
        issue_title=issue_title,
        repo=repo,
        status=status,
        session_id=session_id,
        session_url=session_url,
        pr_url=None,
        raw_response=devin_response,
    )

    github_comment = (
        "🤖 Devin remediation session triggered.\n\n"
        f"- Issue: #{issue_number}\n"
        f"- Status: `{status}`\n"
        f"- Devin session: {session_url or session_id}\n\n"
        "The orchestrator will track this task in `/tasks` and `/metrics`."
    )

    comment_result = comment_on_issue(repo=repo, issue_number=issue_number, body=github_comment)

    return {
        "issue_number": issue_number,
        "repo": repo,
        "status": status,
        "devin_session_id": session_id,
        "devin_session_url": session_url,
        "github_comment": comment_result,
    }


def build_devin_prompt(repo: str, issue_number: int, issue_title: str, issue_body: str, issue_url: str) -> str:
    return f"""
You are Devin, acting as an autonomous software engineer.

Repository:
https://github.com/{repo}

GitHub issue:
#{issue_number} - {issue_title}
{issue_url}

Issue body:
{issue_body}

Objective:
Remediate this issue by making the smallest safe code change possible.

Instructions:
1. Clone and inspect the repository.
2. Identify one endpoint or helper that processes URL or query parameters.
3. Add basic validation or hardening for unsafe input.
4. Add or update a small relevant test.
5. Run the most relevant tests.
6. Open a pull request against the repository.
7. In the PR description, explain:
   - security risk
   - implementation approach
   - tests run
   - any remaining risks

Constraints:
- Keep the change narrow and low risk.
- Prefer existing Superset patterns.
- Do not perform a broad refactor.
- Do not change unrelated behavior.

Return a concise final summary with:
- files changed
- tests run
- PR URL
- remaining risks
""".strip()
