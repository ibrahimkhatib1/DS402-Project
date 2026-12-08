# DS402 Final Project: Agentic Student Support

This repository contains two completed class projects:

1. **Student Assignment Reminder Workflow** built in local n8n.
2. **Secure Student Feedback Analysis Agent** built in Python with Streamlit, DistilBERT, and the OpenAI Agents SDK.

The n8n project reads the owner's private Canvas calendar feed and records reminders in its execution history. Email delivery is planned. The feedback project demonstrates revision guidance using a published instructor-feedback example from [ArgRewrite V.2, Appendix D.2](https://arxiv.org/html/2206.01677#A4.SS2).

## Contributor

Ibrahim Khatib — project owner, developer, tester, and presenter.

## Project 1: n8n Assignment Reminder

The workflow runs every Monday at 8:00 AM Eastern and can also be executed immediately for testing. It reads upcoming events from a private Canvas calendar feed, parses assignment details, validates required fields, calculates urgency, and uses one low-cost OpenAI call for a concise reminder. It provides separate fallbacks for an unavailable calendar or model request and produces an execution summary. It runs locally in Docker and does not require an n8n Cloud subscription.

Files:

- `n8n/assignment_reminder_workflow.json` — importable n8n workflow
- `n8n/compose.yaml` — local n8n configuration
- `n8n/README.md` — setup, import, test, and demo instructions

## Project 2: Feedback Analysis Agent

The Streamlit app masks common identifiers and uses OpenAI to turn instructor feedback into student-facing revision steps. Local DistilBERT sentiment and keyword theme counts are available under **Analysis details**. The reply is based on the feedback text and optional draft excerpt.

Students paste feedback from a professor or attach a TXT, Markdown, or CSV file. To include an excerpt of their work, they add `My submission:` on its own line and paste the excerpt below. With an API key, each new review automatically generates brief revision advice. The app saves replies in local chat history and uses local suggestions when OpenAI is unavailable.

## Quick start

Use Python 3.11 or newer:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env.local
```

Add your own `OPENAI_API_KEY` and private `CANVAS_ICAL_URL` to `.env.local`. Never commit either value. Treat the calendar URL like a password because anyone who has it may be able to read the feed.

Run the web application:

```bash
streamlit run app.py
```

Open `http://localhost:8501`.

Run the deterministic smoke test:

```bash
python scripts/smoke_test.py
```

Run all automated tests:

```bash
pytest -q
```

## Security and cost controls

- API keys stay in ignored environment files or n8n credentials.
- The private Canvas feed URL stays in the ignored local environment file and never appears in the workflow export or submission ZIP.
- The weekly trigger runs only while the local Docker service is available; a missed run can execute when the service returns within seven days.
- The agent receives redacted, structured results rather than raw personal information.
- Inputs are limited to 100 comments and 500 characters per comment.
- The model is asked to use a read-only analysis tool and cannot modify records.
- The OpenAI report uses one bounded request with `gpt-5-mini` by default.
- n8n listens only on `127.0.0.1` in the supplied Docker configuration.

## Repository structure

```text
DS402-Project/
├── app.py
├── feedback_agent/
├── data/
├── n8n/
├── scripts/
├── tests/
├── docs/
├── requirements.txt
└── README.md
```

See `docs/architecture.md` and `docs/evaluation.md` for the design and verification evidence. The classroom presentation and final report are maintained separately for LMS submission rather than stored in this source repository.
