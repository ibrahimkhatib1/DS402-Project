# Local n8n Workflow

The workflow runs locally and does not require an n8n Cloud subscription.

## Start n8n

From this directory:

```bash
docker compose up -d
```

Open `http://localhost:5678`, create the local owner account if needed, and import `assignment_reminder_workflow.json`.

## Private local settings

Copy `.env.example` to `.env.local`, then add your OpenAI key and private Canvas calendar feed URL. Start n8n with the local settings file:

```bash
docker compose --env-file ../.env.local up -d
```

The Canvas feed URL acts like a private access token. Do not place it or the OpenAI key in the workflow JSON, Compose file, screenshots, GitHub, or ZIP. The workflow reads both values from the local container environment. If Canvas cannot be reached, it uses one clearly labeled demonstration record. If OpenAI cannot be reached, it returns a deterministic reminder.

## Test

1. Open **Canvas Assignment Reminder and Support**.
2. Confirm the workflow is active so **Weekly Monday 8 AM** can run in the `America/New_York` timezone.
3. Select **Execute Workflow** to test it immediately without waiting for Monday.
4. Confirm **Fetch Canvas Calendar** and **Parse Canvas Assignments** return upcoming calendar items.
5. Confirm the next assignment reminder and final execution summary identify `Canvas calendar` as the data source.
6. Open **Executions** to show the observable run history.

The schedule works only while local n8n is running. If the laptop or Docker service is unavailable at the scheduled time, the workflow is configured to run the most recent missed check when service returns within seven days.
