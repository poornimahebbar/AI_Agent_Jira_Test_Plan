import streamlit as st

from config_store import load_settings, save_settings


st.title("Settings")
settings = load_settings()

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
    payload = {
        "jira_url": jira_url,
        "jira_email": jira_email,
        "jira_api_token": jira_api_token,
        "llm_provider": llm_provider,
        "llm_model": llm_model,
        "lm_studio_url": lm_studio_url,
        "groq_api_key": groq_api_key,
    }
    save_settings(payload)
    st.success("Settings were saved successfully.")
