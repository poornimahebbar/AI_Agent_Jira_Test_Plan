import re
from typing import Any, Dict, List

import requests


def _flatten_adf_blocks(node: Any) -> List[str]:
    chunks: List[str] = []
    if isinstance(node, str):
        return [node]

    if isinstance(node, dict):
        text = node.get("text")
        if text:
            chunks.append(text)

        for child in node.get("content", []):
            chunks.extend(_flatten_adf_blocks(child))
        return chunks

    if isinstance(node, list):
        for item in node:
            chunks.extend(_flatten_adf_blocks(item))
        return chunks

    return chunks


def _extract_description_text(description_value: Any) -> str:
    if not description_value:
        return "Not specified"

    if isinstance(description_value, str):
        return description_value.strip() or "Not specified"

    if isinstance(description_value, dict):
        text = "\n".join(_flatten_adf_blocks(description_value)).strip()
        if text:
            return text

    return "Not specified"


def _extract_acceptance_criteria(text: str) -> str:
    if not text:
        return "Not specified"

    cleaned = text.replace("\r\n", "\n")
    match = re.search(r"Acceptance Criteria:?\s*(.*)", cleaned, flags=re.IGNORECASE | re.DOTALL)
    if match:
        criteria = match.group(1).strip()
        if criteria:
            return criteria

    return cleaned


def fetch_ticket(ticket_key: str, jira_url: str, jira_email: str, jira_api_token: str) -> Dict[str, Any]:
    if not ticket_key:
        raise ValueError("Ticket key is required.")

    normalized_key = ticket_key.strip().upper()
    api_url = f"{jira_url.rstrip('/')}/rest/api/2/issue/{normalized_key}"

    response = requests.get(api_url, auth=(jira_email, jira_api_token), timeout=30)
    if response.status_code != 200:
        raise RuntimeError(
            f"Jira request failed for {normalized_key}: HTTP {response.status_code} - {response.text[:300]}"
        )

    payload = response.json()
    fields = payload.get("fields", {})
    summary = fields.get("summary", "Not specified")
    description_value = fields.get("description")
    description_text = _extract_description_text(description_value)
    acceptance_criteria = _extract_acceptance_criteria(description_text)

    return {
        "key": payload.get("key", normalized_key),
        "summary": summary,
        "description": description_text,
        "acceptance_criteria": acceptance_criteria,
        "raw": payload,
    }
