import json

import pytest

from feedback_agent.analysis import RuleBasedSentimentAnalyzer, analyze_feedback, build_agent_snapshot, extract_themes
from feedback_agent.security import redact_pii, validate_comments


def test_redaction_removes_common_identifiers():
    text, labels = redact_pii("Email student@example.com or call 814-555-1212. Student ID 1234567.")
    assert "student@example.com" not in text
    assert "814-555-1212" not in text
    assert "1234567" not in text
    assert set(labels) == {"EMAIL", "PHONE", "STUDENT_ID"}


def test_redaction_handles_student_id_with_is():
    text, labels = redact_pii("My student ID is 1234567 and Canvas shows late.")
    assert text == "My [STUDENT_ID] and Canvas shows late."
    assert labels == ["STUDENT_ID"]


def test_rule_based_sentiment_has_three_classes():
    analyzer = RuleBasedSentimentAnalyzer()
    assert analyzer.classify("The lecture was clear and useful.")[0] == "positive"
    assert analyzer.classify("The instructions were confusing and bad.")[0] == "negative"
    assert analyzer.classify("The assignment opened on Friday.")[0] == "neutral"


def test_themes_are_extracted():
    themes = extract_themes("The assignment instructions were confusing and the workload was heavy.")
    assert "Clarity" in themes
    assert "Workload" in themes


def test_agent_snapshot_contains_only_redacted_feedback():
    result = analyze_feedback(
        ["My email is student@example.com and the rubric was unclear."],
        analyzer=RuleBasedSentimentAnalyzer(),
    )
    snapshot = build_agent_snapshot(result)
    assert "student@example.com" not in snapshot
    assert "[EMAIL]" in snapshot
    assert "original_feedback" not in snapshot
    assert json.loads(snapshot)["sentiment_counts"]["negative"] == 1
    assert json.loads(snapshot)["action_plan"][0]["steps"]


def test_action_plan_prioritizes_negative_feedback_and_provides_steps():
    result = analyze_feedback(
        [
            "The assignment instructions were confusing.",
            "The examples were unclear.",
            "The workload was heavy.",
            "The lecture content was useful.",
        ],
        analyzer=RuleBasedSentimentAnalyzer(),
    )
    first = result.action_plan[0]
    assert first.theme == "Clarity"
    assert first.priority == "High"
    assert len(first.steps) == 3
    assert "negative" in first.evidence


def test_batch_limit_is_enforced():
    with pytest.raises(ValueError, match="maximum"):
        validate_comments(["ok"] * 101)
