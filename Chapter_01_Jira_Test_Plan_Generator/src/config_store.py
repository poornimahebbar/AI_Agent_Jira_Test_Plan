import json
import os
import re
from pathlib import Path
from typing import Any, Dict

ROOT_DIR = Path(__file__).resolve().parent
ENV_PATH = ROOT_DIR / ".env"
CONFIG_PATH = ROOT_DIR / "config.json"

CANONICAL_KEYS = {
    "jira_url": ["jira_url", "jira_url"],
    "jira_email": ["jira_email", "jira_email_address", "jira_email_id", "email"],
    "jira_api_token": ["jira_api_token", "jira_token", "api_token"],
    "llm_provider": ["llm_provider", "provider", "model_provider"],
    "llm_model": ["llm_model", "model", "lm_model"],
    "lm_studio_url": ["lm_studio_url", "ollama_url", "base_url", "local_llm_url"],
    "groq_api_key": ["groq_api_key", "groq_key", "api_key"],
}


def _normalize_key(raw_key: str) -> str:
    key = raw_key.strip().lower().replace("-", "_").replace(" ", "_")
    key = re.sub(r"__+", "_", key)
    return key


def _parse_env_file(path: Path = ENV_PATH) -> Dict[str, Any]:
    values: Dict[str, Any] = {}
    if not path.exists():
        return values

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        if "=" in line:
            key_part, value_part = line.split("=", 1)
        elif " - " in line:
            key_part, value_part = line.split(" - ", 1)
        else:
            continue

        key = _normalize_key(key_part)
        value = value_part.strip().strip('"').strip("'")

        if not key:
            continue

        for canonical_key, aliases in CANONICAL_KEYS.items():
            if key in aliases or key == canonical_key:
                values[canonical_key] = value
                break

        if key in {"jira", "url"}:
            values["jira_url"] = value

    return values


def load_settings() -> Dict[str, Any]:
    settings: Dict[str, Any] = {}
    settings.update(_parse_env_file())

    if CONFIG_PATH.exists():
        try:
            with CONFIG_PATH.open("r", encoding="utf-8") as handle:
                config_values = json.load(handle)
            if isinstance(config_values, dict):
                settings.update(config_values)
        except json.JSONDecodeError:
            pass

    for env_key, env_value in os.environ.items():
        normalized = _normalize_key(env_key)
        if normalized in {"jira_url", "jira_email", "jira_api_token", "llm_provider", "llm_model", "lm_studio_url", "groq_api_key"}:
            settings[normalized] = env_value

    settings.setdefault("jira_url", "https://poornihebbar.atlassian.net/")
    settings.setdefault("jira_email", "poornihebbar@gmail.com")
    settings.setdefault("llm_provider", "ollama")
    settings.setdefault("llm_model", "Qwen2.5:1b")
    settings.setdefault("lm_studio_url", "http://localhost:1234/v1")
    settings.setdefault("groq_api_key", "")

    return settings


def save_settings(new_settings: Dict[str, Any]) -> None:
    existing = load_settings()
    existing.update(new_settings)
    with CONFIG_PATH.open("w", encoding="utf-8") as handle:
        json.dump(existing, handle, indent=2)


def get_required_settings() -> Dict[str, Any]:
    settings = load_settings()
    missing = []
    if not settings.get("jira_url"):
        missing.append("jira_url")
    if not settings.get("jira_email"):
        missing.append("jira_email")
    if not settings.get("jira_api_token"):
        missing.append("jira_api_token")

    return {
        "settings": settings,
        "missing": missing,
    }
