import argparse
import json
import requests


def main():
    parser = argparse.ArgumentParser(description="Simulate a GitHub issue labeled event.")
    parser.add_argument("--url", default="http://localhost:8000/webhook/github")
    parser.add_argument("--repo", default="devin-dridge/superset")
    parser.add_argument("--issue-number", type=int, default=1)
    parser.add_argument("--title", default="Improve input validation for URL parameters")
    args = parser.parse_args()

    payload = {
        "action": "labeled",
        "label": {"name": "devin-remediate"},
        "repository": {"full_name": args.repo},
        "issue": {
            "number": args.issue_number,
            "title": args.title,
            "html_url": f"https://github.com/{args.repo}/issues/{args.issue_number}",
            "body": """
## Context

Some Superset endpoints accept user-provided URL or query parameters.

## Task

Find one endpoint or helper that processes URL/query parameters and add basic validation.

## Acceptance Criteria

- At least one validation improvement is added
- Invalid input is rejected or handled safely
- Existing valid behavior still works
- A small test is added or updated
- A pull request is created
""".strip(),
        },
    }

    response = requests.post(args.url, json=payload, timeout=30)
    print(f"Status: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except requests.exceptions.JSONDecodeError:
        print(response.text)


if __name__ == "__main__":
    main()
