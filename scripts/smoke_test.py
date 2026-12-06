"""Fast offline smoke test for the feedback-analysis path."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from feedback_agent.analysis import RuleBasedSentimentAnalyzer, analyze_feedback, build_agent_snapshot


def main() -> None:
    comments = [
        "The examples were clear and useful.",
        "The assignment instructions were confusing.",
        "The quiz was available on Friday.",
        "Email me at demo@example.com about the rubric.",
    ]
    result = analyze_feedback(comments, analyzer=RuleBasedSentimentAnalyzer())
    snapshot = build_agent_snapshot(result)
    assert result.sentiment_counts == {"negative": 1, "neutral": 2, "positive": 1}
    assert "demo@example.com" not in snapshot
    assert "[EMAIL]" in snapshot
    print("Smoke test passed")
    print(result.sentiment_counts)
    print(result.theme_counts)


if __name__ == "__main__":
    main()
