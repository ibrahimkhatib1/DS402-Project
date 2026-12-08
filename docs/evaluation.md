# Evaluation Plan and Results

## Functional checks

| Requirement | Verification |
|---|---|
| n8n imports successfully | Passed in local n8n 2.47.3 |
| Canvas calendar connection | Passed; the private feed returned five upcoming items in the 30-day window |
| Weekly automation | Configured for Monday at 8:00 AM Eastern with a seven-day missed-run window |
| n8n runs end to end | Passed on December 7, 2026; the complete calendar and reminder path completed successfully |
| Assignment validation | Passed; five live calendar items were valid and none were rejected |
| Next deadline selection | Passed; Oral Presentation due December 10, 2026 was selected |
| Feedback app works without OpenAI | Passed with both DistilBERT and deterministic fallback paths |
| Three sentiment classes are available | Passed in automated tests |
| Identifiers are removed | Passed for email, phone, and two student-ID wordings |
| Action plan | Passed; strongest themes produce prioritized, evidence-linked next steps |
| Agent uses only approved data | Implemented as one read-only function tool |
| OpenAI report agent | Passed on December 8, 2026; called the approved snapshot tool once and returned grounded next steps |
| Automated tests | 9 passed |
| Repository contains no secret | Verified before packaging |

## Demo case and historical model check

The current demo uses a paraphrase of published expert feedback from [ArgRewrite V.2, Appendix D.2](https://arxiv.org/html/2206.01677#A4.SS2). The case checks whether the reply addresses stance, organization, and rebuttal. The case is a demonstration and has no dataset-wide evaluation score.

The real local DistilBERT run analyzed 12 synthetic comments: 4 negative, 0 neutral, and 8 positive, with 56.3% average confidence. The most common themes were Course content (6), Clarity (4), and Workload (4). The public DistilBERT model is a general multilingual sentiment model, not a model trained specifically on this course. Mixed sentiment, sarcasm, and apparently neutral statements remain known limitations.

The OpenAI reminder path was verified successfully with `gpt-5-mini`. The final n8n run read five live Canvas items, counted three as urgent and two as upcoming, and selected the closest deadline. It returned generated reminder text with `ai_used: true`, `fallback_used: false`, and no API error. The calendar and model stages each preserve a deterministic fallback for an expired link, invalid key, or unavailable network.

The feedback report agent was reverified with `gpt-5-mini` after adding the action plan. It called its single approved tool exactly once and returned Overview, Strongest themes, Recommended next steps, and Limitations sections grounded in the redacted snapshot. The deterministic action plan remains available even when OpenAI is unavailable.

## Success criteria

- Both projects run locally from documented commands.
- The n8n workflow retrieves live Canvas calendar items and produces a reminder and execution summary.
- The feedback app analyzes the provided sample, redacts identifiers, and produces evidence-linked action steps.
- A new review can use one bounded OpenAI agent run. Reopening a saved review reuses its reply.
- All unit tests pass.
- The final ZIP contains source code, workflow JSON, documentation, sample data, and presentation, with no credentials.

## Responsible-use statement

The n8n workflow uses the project owner's real course-calendar metadata with consent. The private feed link remains local and excluded from source files. The feedback project uses synthetic comments and should not be used to evaluate, rank, discipline, or make decisions about real students.
