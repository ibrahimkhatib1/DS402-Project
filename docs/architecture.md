# Architecture

## Project 1: n8n assignment workflow

```text
Weekly Monday 8 AM
        |
Fetch Canvas Calendar
    |
Parse Canvas Assignments
    |
Validate and Prioritize
    |
Select Next Assignment
    |
OpenAI Reminder (optional)
    |
Safe Reminder Output
    |
Execution Summary
```

The workflow runs in local Docker. A weekly trigger starts it every Monday at 8:00 AM Eastern. The same Schedule Trigger runs immediately when **Execute Workflow** is selected, so no separate manual-trigger node is required for testing or the classroom demo. It reads the owner's private Canvas iCal feed from an ignored environment variable, converts upcoming calendar events into assignment records, and validates the records before any model call. It selects the next valid deadline and uses a deterministic fallback if OpenAI is unavailable. A separate fallback keeps the workflow demonstrable if the calendar feed cannot be reached. The final node returns the data source, record totals, rejected-record details, urgency counts, reminder text, and execution timestamp.

## Project 2: feedback analysis agent

```text
Pasted or attached instructor feedback and optional draft excerpt
        |
Validate and redact identifiers
        |
Local three-class DistilBERT
        |
Theme counts, confidence, and action plan
        |
Redacted feedback and optional draft excerpt
        |
OpenAI report agent with one read-only tool
        |
Revision advice, local history, and execution audit
```

The Streamlit app handles intake and saves reviews locally. DistilBERT and theme extraction provide local analysis details. The OpenAI Agents SDK uses one read-only tool to retrieve the bounded feedback and draft text and generates concise revision steps. Local suggestions are available if the model request fails.

## Course-topic mapping

- **Prompt engineering:** constrained system prompt and grounded report format
- **Transformers:** DistilBERT three-class sentiment classification
- **Agents:** OpenAI report agent with a read-only function tool
- **MCP concepts:** explicit tool schema, allowlisted access, data treated as data
- **Security:** redaction, input limits, secret isolation, localhost services
- **Observability:** n8n execution history, local tool audit, confidence scores
- **End-to-end automation:** input through validated output in both projects
