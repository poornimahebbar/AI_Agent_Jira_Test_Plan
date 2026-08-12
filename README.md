# AI Agent Jira Test Plan

This project is a lightweight internal QA productivity app that turns a Jira ticket into a test case draft using a local or hosted LLM.

## Features

- Chat-style UI for prompting test generation from Jira tickets
- Jira REST API integration for fetching issue details
- Support for multiple LLM providers:
  - Ollama
  - LM Studio
  - Groq
- Local configuration storage using `.env` and JSON settings
- Template-based test case generation for Jira acceptance criteria

## Project Structure

```text
AI_Agent_Jira_TestCases/
├── Chapter_01_Jira_Test_Plan_Generator/
│   ├── src/
│   │   ├── app.py
│   │   ├── config_store.py
│   │   ├── jira_client.py
│   │   ├── llm_client.py
│   │   ├── pages/
│   │   ├── .env
│   │   ├── requirements.txt
│   │   └── Plan.md
│   └── template/
│       └── testcase_creator.md
├── README.md
├── .gitignore
└── .env.example
```

## Quick Start

1. Open the project folder.
2. Install dependencies:

```powershell
cd "Chapter_01_Jira_Test_Plan_Generator\src"
py -m pip install -r requirements.txt
```

3. Update the `.env` file with your Jira and LLM settings.
4. Run the app:

```powershell
py -m streamlit run app.py
```

## Notes

- The project is intended as a single-user internal tool.
- The app reads Jira credentials from local configuration and does not hardcode credentials in source files.
- Ollama and LM Studio can be used locally, while Groq is available as a fallback provider.

## Tech Stack

- Python
- Streamlit
- Jira REST API
- OpenAI-compatible local LLM endpoints
- GitHub for source control
