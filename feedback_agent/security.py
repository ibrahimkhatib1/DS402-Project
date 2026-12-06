"""Input limits and lightweight PII redaction for synthetic classroom feedback."""

from __future__ import annotations

import re


MAX_COMMENTS = 100
MAX_COMMENT_LENGTH = 500

_PATTERNS = (
    (re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), "[EMAIL]"),
    (re.compile(r"(?<!\d)(?:\+?1[ .-]?)?(?:\(?\d{3}\)?[ .-]?)\d{3}[ .-]?\d{4}(?!\d)"), "[PHONE]"),
    (
        re.compile(
            r"\b(?:student\s*(?:id|number)|id)\s*(?:is\s*)?[:#-]?\s*[A-Z]?\d{5,10}\b",
            re.I,
        ),
        "[STUDENT_ID]",
    ),
)


def validate_comments(comments: list[str]) -> list[str]:
    """Normalize feedback and enforce bounded inputs."""
    if not comments:
        raise ValueError("At least one feedback comment is required.")
    if len(comments) > MAX_COMMENTS:
        raise ValueError(f"A maximum of {MAX_COMMENTS} comments can be analyzed at once.")
    cleaned: list[str] = []
    for comment in comments:
        value = str(comment).strip()
        if not value:
            continue
        if len(value) > MAX_COMMENT_LENGTH:
            raise ValueError(f"Each comment must be {MAX_COMMENT_LENGTH} characters or fewer.")
        cleaned.append(value)
    if not cleaned:
        raise ValueError("The feedback contains no non-empty comments.")
    return cleaned


def redact_pii(text: str) -> tuple[str, list[str]]:
    """Replace common identifiers and return the applied redaction labels."""
    redacted = text
    labels: list[str] = []
    for pattern, replacement in _PATTERNS:
        redacted, count = pattern.subn(replacement, redacted)
        if count:
            labels.append(replacement.strip("[]"))
    return redacted, labels
