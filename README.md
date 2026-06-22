# AI-Powered HR Assistant 🤖

An HR assistant chatbot that answers employee questions by calling the right tools (functions). Built with **LangChain**, **LangSmith**, **Google Gemini**, and **Gradio**.

The assistant decides on its own when a tool is needed, executes it, and turns the result into a natural-language answer. It also remembers the conversation, streams its replies, and refuses to invent answers when a tool or record is missing.

## Features

- **Tool calling**: the model picks the correct function for each question and passes valid arguments.
- **Four HR tools**:
  - `get_employee_details(employee_id)` – name, department, role
  - `check_leave_balance(employee_id)` – remaining and used leave days
  - `generate_interview_questions(job_role)` – interview questions for a role
  - `get_company_policy(topic)` – company policies (remote work, salary, working hours, vacation)
- **Multi-turn memory**: follow-up questions keep context (e.g. "now give me his full details").
- **Streaming responses**: answers are typed out progressively.
- **Hallucination guard**: unknown tool names are caught, and missing records return a clear "not found" message instead of made-up data.
- **LangSmith tracing**: every step (tool choice, execution, final answer) is traced when enabled.
- **Gradio web UI**: a clean chat interface in the browser.

## Project structure

```
hr/
├── hr_tools.py        # The four HR tools (mocked data)
├── hr_assistant.py    # Model setup, tool-calling logic, multi-turn + streaming
├── app.py             # Gradio chat interface
├── requirements.txt
├── .env.example       # Template for your API keys
├── .gitignore
└── README.md
```

## Setup

1. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. Install the dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Add your keys. Copy `.env.example` to `.env` and fill in your real keys:

   ```
   GOOGLE_API_KEY=your_gemini_api_key_here
   LANGSMITH_TRACING=true
   LANGSMITH_API_KEY=your_langsmith_api_key_here
   LANGSMITH_PROJECT=hr-assistant
   ```

   - Gemini key: https://aistudio.google.com/apikey
   - LangSmith key: https://smith.langchain.com (Settings → API Keys)

## Run

```powershell
python app.py
```

Then open the local URL shown in the terminal (e.g. `http://127.0.0.1:7860`).

## Example conversation

> **User:** What is the leave balance for employee E12345?
> **Assistant:** The leave balance for employee E12345 is 12 remaining leave days and 9 used leave days.
>
> **User:** Now give me his full details
> **Assistant:** Ali Al-Zahrani works in the Engineering department as an ML Engineer.
>
> **User:** What is the company policy on remote work?
> **Assistant:** Employees may work remotely up to 3 days per week with manager approval.

## Notes

- The tools return **mocked data** for demonstration; in production they would query a real HR database.
- Gemini's free tier has a limited daily request quota; if you hit a `429 RESOURCE_EXHAUSTED` error, wait for the quota to reset (midnight Pacific time) or upgrade the project tier.
- Built as an individual course project.
