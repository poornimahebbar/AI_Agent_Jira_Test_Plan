import os
from pathlib import Path
from typing import Dict, Optional

from openai import OpenAI


def load_template_text(template_path: Optional[Path] = None) -> str:
    base_dir = Path(__file__).resolve().parent
    if template_path is None:
        candidates = [
            base_dir / "templates" / "testcase_creator.md",
            base_dir.parent / "template" / "testcase_creator.md",
            base_dir / "template" / "testcase_creator.md",
        ]
        for candidate in candidates:
            if candidate.exists():
                return candidate.read_text(encoding="utf-8")
        raise FileNotFoundError("Could not locate the test case template file.")
    return template_path.read_text(encoding="utf-8")


def build_prompt(ticket_data: Dict[str, str], template_text: str) -> str:
    summary = ticket_data.get("summary", "Not specified")
    description = ticket_data.get("description", "Not specified")
    acceptance = ticket_data.get("acceptance_criteria", "Not specified")

    requirement_block = (
        f"Ticket: {ticket_data.get('key', 'N/A')}\n"
        f"Summary: {summary}\n\n"
        f"Description:\n{description}\n\n"
        f"Acceptance Criteria:\n{acceptance}"
    )

    return template_text.replace("[PASTE REQUIREMENTS HERE]", requirement_block)


def generate_with_ollama(prompt: str, base_url: str, model: str) -> str:
    client = OpenAI(base_url=base_url, api_key="lm-studio")
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a senior QA Engineer writing test cases."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content.strip()


def generate_with_groq(prompt: str, api_key: str, model: str = "llama-3.1-8b-instant") -> str:
    client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a senior QA Engineer writing test cases."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content.strip()


def generate_test_cases(ticket_data: Dict[str, str], template_text: str, provider: str = "ollama", model: Optional[str] = None, base_url: Optional[str] = None, groq_api_key: Optional[str] = None) -> str:
    prompt = build_prompt(ticket_data, template_text)
    provider_name = (provider or "ollama").lower()
    selected_model = model or os.getenv("LLM_MODEL", "Qwen2.5:1b")
    selected_base_url = base_url or os.getenv("LM_STUDIO_URL", "http://localhost:1234/v1")

    try:
        if provider_name == "groq":
            if not groq_api_key:
                raise ValueError("Groq API key is missing.")
            return generate_with_groq(prompt, groq_api_key, model="llama-3.1-8b-instant")

        if provider_name in {"ollama", "lm_studio"}:
            return generate_with_ollama(prompt, selected_base_url, selected_model)

        raise ValueError(f"Unsupported provider: {provider_name}")
    except Exception:
        if provider_name in {"ollama", "lm_studio"} and groq_api_key:
            return generate_with_groq(prompt, groq_api_key, model="llama-3.1-8b-instant")
        raise
