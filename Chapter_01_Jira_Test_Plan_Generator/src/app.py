import re
import sys
from pathlib import Path

import streamlit as st

from config_store import load_settings, save_settings
from jira_client import fetch_ticket
from llm_client import generate_test_cases, load_template_text

ROOT_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = ROOT_DIR / "template" / "testcase_creator.md"


st.set_page_config(page_title="Jira Test Case Generator", page_icon="🧪")


# ---------- helpers ----------
def extract_jira_key(text: str):
    match = re.search(r"\b[A-Z]+-\d+\b", text or "")
    return match.group(0) if match else None


# ---------- app state ----------
if "settings" not in st.session_state:
    st.session_state.settings = load_settings()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ---------- layout ----------
with st.sidebar:
    st.title("Settings")
    settings = st.session_state.settings

    jira_url = st.text_input("Jira URL", value=settings.get("jira_url", "https://poornihebbar.atlassian.net/"))
    jira_email = st.text_input("Jira Email", value=settings.get("jira_email", "poornihebbar@gmail.com"))
    jira_api_token = st.text_input("Jira API Token", value=settings.get("jira_api_token", ""), type="password")

    provider_options = ["ollama", "lm_studio", "groq"]
    current_provider = settings.get("llm_provider", "ollama").lower()
    provider_index = provider_options.index(current_provider) if current_provider in provider_options else 0
    llm_provider = st.selectbox("LLM Provider", provider_options, index=provider_index)

    llm_model = st.text_input("LLM Model", value=settings.get("llm_model", "Qwen2.5:1b"))
    lm_studio_url = st.text_input("LM Studio URL", value=settings.get("lm_studio_url", "http://localhost:1234/v1"))
    groq_api_key = st.text_input("Groq API Key", value=settings.get("groq_api_key", ""), type="password")

    if st.button("Save Settings"):
        new_settings = {
            "jira_url": jira_url,
            "jira_email": jira_email,
            "jira_api_token": jira_api_token,
            "llm_provider": llm_provider,
            "llm_model": llm_model,
            "lm_studio_url": lm_studio_url,
            "groq_api_key": groq_api_key,
        }
        save_settings(new_settings)
        st.session_state.settings = new_settings
        st.success("Settings saved.")

st.title("Jira Test Case Generator")

user_message = st.chat_input("Ask for test cases, e.g. 'create test cases for KAN-1'")

if user_message:
    st.session_state.chat_history.append({"role": "user", "content": user_message})

    jira_key = extract_jira_key(user_message)
    if not jira_key:
        st.session_state.chat_history.append({"role": "assistant", "content": "I could not find a Jira key in your message. Please mention a key like KAN-1."})
    else:
        try:
            settings = st.session_state.settings
            ticket_data = fetch_ticket(
                ticket_key=jira_key,
                jira_url=settings.get("jira_url", "https://poornihebbar.atlassian.net/"),
                jira_email=settings.get("jira_email", "poornihebbar@gmail.com"),
                jira_api_token=settings.get("jira_api_token", ""),
            )

            template_text = load_template_text(TEMPLATE_PATH)
            output = generate_test_cases(
                ticket_data=ticket_data,
                template_text=template_text,
                provider=settings.get("llm_provider", "ollama"),
                model=settings.get("llm_model", "Qwen2.5:1b"),
                base_url=settings.get("lm_studio_url", "http://localhost:1234/v1"),
                groq_api_key=settings.get("groq_api_key", ""),
            )
            st.session_state.chat_history.append({"role": "assistant", "content": output})
        except Exception as exc:
            st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {str(exc)}"})

for item in st.session_state.chat_history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
