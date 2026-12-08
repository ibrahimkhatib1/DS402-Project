"""Deterministic preprocessing, sentiment classification, and theme extraction."""

from __future__ import annotations

import json
import os
from collections import Counter
from dataclasses import asdict, dataclass
from typing import Any, Protocol

from .security import redact_pii, validate_comments


DEFAULT_MODEL = "lxyuan/distilbert-base-multilingual-cased-sentiments-student"

THEMES: dict[str, set[str]] = {
    "Clarity": {"clear", "confusing", "unclear", "explain", "instructions", "example", "examples"},
    "Workload": {"workload", "assignment", "project", "hours", "heavy", "deadline", "deadlines"},
    "Pace": {"pace", "fast", "slow", "rushed", "time"},
    "Assessment": {"quiz", "exam", "grade", "grading", "rubric", "feedback"},
    "Support": {"help", "helpful", "support", "office", "instructor", "response", "questions"},
    "Technology": {"website", "canvas", "software", "colab", "technical", "link"},
    "Course content": {"lecture", "topic", "material", "lab", "lesson", "content"},
}

ACTION_LIBRARY: dict[str, list[str]] = {
    "Clarity": [
        "Rewrite the most confusing instructions in plain language.",
        "Add one completed example or model response.",
        "Use a short comprehension check before the next assignment.",
    ],
    "Workload": [
        "Compare the estimated workload with the learning objective.",
        "Break large assignments into smaller milestones.",
        "Publish major deadlines together so students can plan ahead.",
    ],
    "Pace": [
        "Identify the topics students describe as rushed or slow.",
        "Adjust the next lesson's pacing or add a short review.",
        "Check understanding before moving to the next topic.",
    ],
    "Assessment": [
        "Review the rubric and grading expectations for unclear criteria.",
        "Share an example that demonstrates the expected quality.",
        "Explain common mistakes before the next assessment.",
    ],
    "Support": [
        "Clarify where and when students can ask for help.",
        "Group recurring questions into a short FAQ or review activity.",
        "Follow up with the class after the support change is introduced.",
    ],
    "Technology": [
        "Test the reported link, platform, or software issue.",
        "Provide a backup access method when possible.",
        "Post a brief troubleshooting guide for common failures.",
    ],
    "Course content": [
        "Review the topics receiving the most feedback.",
        "Add another explanation, example, or practice activity.",
        "Ask students whether the change improved understanding.",
    ],
    "Other": [
        "Review the comments manually to identify a more specific pattern.",
        "Ask one focused follow-up question before making a change.",
        "Document the response and check whether the issue continues.",
    ],
}

POSITIVE = {"clear", "helpful", "useful", "great", "good", "excellent", "understood", "learned", "organized"}
NEGATIVE = {"confusing", "unclear", "difficult", "bad", "frustrating", "rushed", "broken", "late", "heavy"}


class SentimentAnalyzer(Protocol):
    backend_name: str

    def classify(self, text: str) -> tuple[str, float, dict[str, float]]: ...


class RuleBasedSentimentAnalyzer:
    """Small offline fallback used when the Transformer cannot load."""

    backend_name = "rule-based fallback"

    def classify(self, text: str) -> tuple[str, float, dict[str, float]]:
        tokens = {token.strip(".,!?;:'\"()[]").lower() for token in text.split()}
        positive = len(tokens & POSITIVE)
        negative = len(tokens & NEGATIVE)
        if positive > negative:
            label, confidence = "positive", min(0.95, 0.62 + 0.1 * (positive - negative))
        elif negative > positive:
            label, confidence = "negative", min(0.95, 0.62 + 0.1 * (negative - positive))
        else:
            label, confidence = "neutral", 0.6
        remainder = (1.0 - confidence) / 2
        scores = {"negative": remainder, "neutral": remainder, "positive": remainder}
        scores[label] = confidence
        return label, confidence, scores


class TransformerSentimentAnalyzer:
    """Lazy three-class DistilBERT classifier."""

    def __init__(self, model_name: str | None = None) -> None:
        self.model_name = model_name or os.getenv("SENTIMENT_MODEL", DEFAULT_MODEL)
        self.backend_name = f"DistilBERT: {self.model_name}"
        self._pipeline: Any | None = None

    def _load(self) -> Any:
        if self._pipeline is None:
            from transformers import pipeline

            self._pipeline = pipeline(
                "text-classification",
                model=self.model_name,
                top_k=None,
                truncation=True,
            )
        return self._pipeline

    def classify(self, text: str) -> tuple[str, float, dict[str, float]]:
        raw = self._load()(text)
        rows = raw[0] if raw and isinstance(raw[0], list) else raw
        scores = {str(item["label"]).lower(): float(item["score"]) for item in rows}
        normalized = {
            "negative": scores.get("negative", scores.get("label_0", 0.0)),
            "neutral": scores.get("neutral", scores.get("label_1", 0.0)),
            "positive": scores.get("positive", scores.get("label_2", 0.0)),
        }
        label = max(normalized, key=normalized.get)
        return label, normalized[label], normalized


@dataclass
class CommentResult:
    original_feedback: str
    redacted_feedback: str
    sentiment: str
    confidence: float
    themes: list[str]
    redactions: list[str]


@dataclass
class ActionRecommendation:
    theme: str
    priority: str
    evidence: str
    steps: list[str]


@dataclass
class AnalysisResult:
    comments: list[CommentResult]
    sentiment_counts: dict[str, int]
    theme_counts: dict[str, int]
    average_confidence: float
    backend: str
    action_plan: list[ActionRecommendation]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def extract_themes(text: str) -> list[str]:
    tokens = {token.strip(".,!?;:'\"()[]").lower() for token in text.split()}
    matches = [theme for theme, words in THEMES.items() if tokens & words]
    return matches or ["Other"]


def build_action_plan(results: list[CommentResult], limit: int = 3) -> list[ActionRecommendation]:
    """Create transparent, evidence-linked next steps from the strongest themes."""
    totals = Counter(theme for row in results for theme in row.themes)
    negative = Counter(
        theme for row in results if row.sentiment == "negative" for theme in row.themes
    )
    ranked = sorted(totals, key=lambda theme: (-negative[theme], -totals[theme], theme))[:limit]
    plan: list[ActionRecommendation] = []
    for theme in ranked:
        negative_count = negative[theme]
        total_count = totals[theme]
        priority = "High" if negative_count >= 2 else "Medium" if negative_count or total_count >= 3 else "Review"
        evidence = f"{total_count} comment(s) mention this theme; {negative_count} are classified as negative."
        plan.append(
            ActionRecommendation(
                theme=theme,
                priority=priority,
                evidence=evidence,
                steps=ACTION_LIBRARY.get(theme, ACTION_LIBRARY["Other"]),
            )
        )
    return plan


def analyze_feedback(comments: list[str], analyzer: SentimentAnalyzer | None = None) -> AnalysisResult:
    clean = validate_comments(comments)
    classifier = analyzer or TransformerSentimentAnalyzer()
    results: list[CommentResult] = []
    for original in clean:
        redacted, redactions = redact_pii(original)
        label, confidence, _scores = classifier.classify(redacted)
        results.append(
            CommentResult(
                original_feedback=original,
                redacted_feedback=redacted,
                sentiment=label,
                confidence=round(float(confidence), 4),
                themes=extract_themes(redacted),
                redactions=redactions,
            )
        )

    sentiment_counts = Counter(row.sentiment for row in results)
    theme_counts = Counter(theme for row in results for theme in row.themes)
    average = sum(row.confidence for row in results) / len(results)
    return AnalysisResult(
        comments=results,
        sentiment_counts={key: sentiment_counts.get(key, 0) for key in ("negative", "neutral", "positive")},
        theme_counts=dict(theme_counts.most_common()),
        average_confidence=round(average, 4),
        backend=classifier.backend_name,
        action_plan=build_action_plan(results),
    )


def build_agent_snapshot(result: AnalysisResult) -> str:
    """Return only redacted, bounded evidence for the report agent."""
    payload = {
        "sentiment_counts": result.sentiment_counts,
        "theme_counts": result.theme_counts,
        "average_confidence": result.average_confidence,
        "action_plan": [asdict(item) for item in result.action_plan],
        "comments": [
            {
                "feedback": row.redacted_feedback,
                "sentiment": row.sentiment,
                "confidence": row.confidence,
                "themes": row.themes,
            }
            for row in result.comments[:25]
        ],
    }
    return json.dumps(payload, ensure_ascii=False)
