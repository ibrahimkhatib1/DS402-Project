# 10–12 Minute Demo Script

## 0:00–1:00 — Problem and project overview

Explain that students miss deadlines when information is fragmented and that instructors cannot consistently review large feedback sets. Introduce the local n8n workflow and the coded feedback-analysis agent.

## 1:00–4:30 — n8n workflow

1. Show the complete workflow canvas.
2. Run the workflow manually.
3. Open the validation node and show that dates and required fields are checked.
4. Show the urgent branch, the generated reminder, and the deterministic fallback.
5. Open the execution summary and execution history.

Key outcome: the workflow turns structured assignment data into a prioritized reminder and records the result without using a paid n8n account.

## 4:30–9:00 — feedback analysis agent

1. Open the Streamlit app with the sample data.
2. Run the local analysis.
3. Point out three-class sentiment, themes, confidence, and redaction.
4. If a valid API key is configured, generate one AI report and open its execution audit.
5. If no valid key is available, explain that local analysis still works and show the bounded report-agent code and tests.

Key outcome: the application combines a local Transformer with a bounded agent while keeping raw identifiers out of the model prompt.

## 9:00–10:30 — security, evaluation, and limitations

Explain input limits, secret handling, synthetic data, localhost-only services, the read-only agent tool, and the n8n fallback. Show the automated test result and mention the limits of synthetic data and general-purpose sentiment models.

## 10:30–12:00 — conclusion and questions

Summarize what each project automates, what worked, and what would be added in a production version.
