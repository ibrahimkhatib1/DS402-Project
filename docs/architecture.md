# Architecture

## Project 1: n8n assignment workflow

```text
Manual Trigger
    |
Load Synthetic Assignments
    |
Validate and Prioritize
    |
Select Urgent Assignment
    |
OpenAI Reminder (optional)
    |
Safe Reminder Output
    |
Execution Summary
```

The workflow runs in local Docker. It validates records before any model call, selects only the most urgent synthetic assignment, and uses a deterministic fallback if the API is unavailable. The final node returns the record totals, rejected-record details, urgency counts, reminder text, and execution timestamp.

## Project 2: feedback analysis agent

```text
CSV or editable table
        |
Validate and redact identifiers
        |
Local three-class DistilBERT
        |
Theme counts and confidence
        |
Redacted analysis snapshot
        |
OpenAI report agent with one read-only tool
        |
Report and execution audit
```

The Streamlit app owns the workflow. The Transformer and theme extraction run locally. The OpenAI Agents SDK manages one report-agent turn. Its only tool returns the bounded, redacted analysis snapshot. The agent cannot write to files, submit grades, or change student records.

## Course-topic mapping

- **Prompt engineering:** constrained system prompt and grounded report format
- **Transformers:** DistilBERT three-class sentiment classification
- **Agents:** OpenAI report agent with a read-only function tool
- **MCP concepts:** explicit tool schema, allowlisted access, data treated as data
- **Security:** redaction, input limits, secret isolation, localhost services
- **Observability:** n8n execution history, local tool audit, confidence scores
- **End-to-end automation:** input through validated output in both projects
