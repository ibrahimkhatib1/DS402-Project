# Local n8n Workflow

The workflow runs locally and does not require an n8n Cloud subscription.

## Start n8n

From this directory:

```bash
docker compose up -d
```

Open `http://localhost:5678`, create the local owner account if needed, and import `assignment_reminder_workflow.json`.

## OpenAI key

The workflow reads `OPENAI_API_KEY` from the container environment. To enable the one optional low-cost reminder call, export your key before starting Docker:

```bash
export OPENAI_API_KEY="your-key"
docker compose up -d
```

Do not place a real key in the workflow JSON, Compose file, screenshots, or ZIP. If the key is missing or the call fails, the workflow returns a deterministic reminder instead.

## Test

1. Open **Student Assignment Reminder and Support**.
2. Select **Execute Workflow**.
3. Confirm three valid assignments and one rejected invalid record.
4. Confirm the urgent reminder and final execution summary.
5. Open **Executions** to show the observable run history.

The sample due dates are calculated relative to the execution date, so the demo remains current.
