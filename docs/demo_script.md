# 10–12 Minute Demo Script

## 0:00–1:00 — Problem and project overview

Explain that students miss deadlines when information is fragmented and that instructors cannot consistently review large feedback sets. Introduce the local n8n workflow and the coded feedback-analysis agent.

## 1:00–4:30 — n8n workflow

1. Show the complete workflow canvas.
2. Point out the Monday 8:00 AM schedule and explain that the Schedule Trigger can also run immediately for testing.
3. Select **Execute Workflow** to run it immediately.
4. Open the Canvas fetch and parser nodes and show the upcoming course events.
5. Open the validation node and show that dates and required fields are checked.
6. Show the selected next deadline, generated reminder, and deterministic fallback.
7. Open the execution summary and execution history.

Key outcome: the workflow turns a live Canvas calendar feed into a prioritized reminder and records the result without using a paid n8n account.

## 4:30–9:00 — feedback analysis agent

1. Open the Streamlit app with the sample data.
2. Run the local analysis.
3. Point out three-class sentiment, themes, confidence, and redaction.
4. If a valid API key is configured, generate one AI report and open its execution audit.
5. If no valid key is available, explain that local analysis still works and show the bounded report-agent code and tests.

Key outcome: the application combines a local Transformer with a bounded agent while keeping raw identifiers out of the model prompt.

## 9:00–10:30 — security, evaluation, and limitations

Explain input limits, secret handling, the private calendar feed, localhost-only services, the read-only agent tool, and both n8n fallbacks. Show the automated test result and mention the limits of synthetic feedback data and general-purpose sentiment models.

## 10:30–12:00 — conclusion and questions

Summarize what each project automates, what worked, and what would be added in a production version.
