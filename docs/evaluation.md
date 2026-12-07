# Evaluation Plan and Results

## Functional checks

| Requirement | Verification |
|---|---|
| n8n imports successfully | Passed in local n8n 2.47.3 |
| n8n runs end to end | Passed; workflow displayed “Workflow executed successfully” |
| Invalid assignment data fails safely | Passed; 3 valid records and 1 rejected record |
| Feedback app works without OpenAI | Passed with both DistilBERT and deterministic fallback paths |
| Three sentiment classes are available | Passed in automated tests |
| Identifiers are removed | Passed for email, phone, and two student-ID wordings |
| Agent uses only approved data | Implemented as one read-only function tool |
| Automated tests | 6 passed |
| Repository contains no secret | Verified before packaging |

## Model evaluation

The real local DistilBERT run analyzed 12 synthetic comments: 4 negative, 0 neutral, and 8 positive, with 56.3% average confidence. The most common themes were Course content (6), Clarity (4), and Workload (4). The public DistilBERT model is a general multilingual sentiment model, not a model trained specifically on this course. Mixed sentiment, sarcasm, and apparently neutral statements remain known limitations.

The OpenAI reminder path was verified successfully with `gpt-5-mini`. The final n8n run returned generated reminder text with `ai_used: true`, `fallback_used: false`, and no API error. Both applications still preserve a tested local or deterministic fallback for an expired key or unavailable network.

## Success criteria

- Both projects run locally from documented commands.
- The n8n workflow produces a reminder and execution summary.
- The feedback app analyzes the provided sample and redacts identifiers.
- The optional agent report uses one bounded OpenAI request.
- All unit tests pass.
- The final ZIP contains source code, workflow JSON, documentation, sample data, and presentation, with no credentials.

## Responsible-use statement

All data is synthetic. The projects support classroom demonstration and should not be used to evaluate, rank, discipline, or make decisions about real students.
