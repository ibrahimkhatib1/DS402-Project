"""Streamlit interface for reviewing course feedback."""

from __future__ import annotations

import csv
import io
import json
import os
import re
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from feedback_agent.analysis import (
    ActionRecommendation,
    AnalysisResult,
    CommentResult,
    RuleBasedSentimentAnalyzer,
    TransformerSentimentAnalyzer,
    analyze_feedback,
)
from feedback_agent.report_agent import generate_report
from feedback_agent.security import redact_pii, validate_comments


ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env.local", override=False)
HISTORY_PATH = ROOT / ".feedback-history.sqlite3"

st.set_page_config(page_title="Feedback Agent", layout="centered")


def history_connection():
    connection = sqlite3.connect(HISTORY_PATH)
    connection.execute(
        "CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY, "
        "created TEXT NOT NULL, analysis TEXT NOT NULL, report TEXT)"
    )
    return connection


def save_review(analysis: AnalysisResult, submitted: dict) -> int:
    payload = analysis.to_dict()
    payload["submitted"] = submitted
    for comment in payload["comments"]:
        comment["original_feedback"] = comment["redacted_feedback"]
    with closing(history_connection()) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO reviews (created, analysis) VALUES (?, ?)",
            (datetime.now().isoformat(timespec="seconds"), json.dumps(payload)),
        )
        return cursor.lastrowid


def open_review(review_id: int) -> None:
    with closing(history_connection()) as connection:
        row = connection.execute(
            "SELECT analysis, report FROM reviews WHERE id = ?", (review_id,)
        ).fetchone()
    if row is None:
        return
    payload = json.loads(row[0])
    submitted = payload.pop("submitted", {})
    payload["comments"] = [CommentResult(**item) for item in payload["comments"]]
    payload["action_plan"] = [ActionRecommendation(**item) for item in payload["action_plan"]]
    st.session_state.update(
        analysis=AnalysisResult(**payload),
        agent_report=json.loads(row[1]) if row[1] else None,
        review_id=review_id,
        submitted=submitted,
    )


def new_chat() -> None:
    for key in ("analysis", "agent_report", "review_id", "submitted"):
        st.session_state.pop(key, None)
    st.session_state.composer_version = st.session_state.get("composer_version", 0) + 1


st.title("Feedback Agent")
st.caption("Turn feedback from your professor into a revision plan.")


@st.cache_resource(show_spinner=False)
def transformer_analyzer() -> TransformerSentimentAnalyzer:
    analyzer = TransformerSentimentAnalyzer()
    analyzer._load()
    return analyzer


def text_comments(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def attachment_comments(file) -> list[str]:
    raw = file.getvalue()
    if len(raw) > 1024 * 1024:
        raise ValueError("Choose a file under 1 MB.")
    content = raw.decode("utf-8-sig")
    extension = Path(file.name).suffix.lower()
    if extension in {".txt", ".md"}:
        return text_comments(content)
    if extension != ".csv":
        raise ValueError("Attach a TXT, Markdown, or CSV file.")
    rows = [row for row in csv.reader(io.StringIO(content), strict=True) if any(cell.strip() for cell in row)]
    if not rows:
        return []
    headers = {"feedback", "comment", "comments", "response", "responses", "text"}
    column = next((index for index, value in enumerate(rows[0]) if value.strip().lower() in headers), None)
    if column is not None:
        return [row[column].strip() for row in rows[1:] if len(row) > column and row[column].strip()]
    if all(len(row) == 1 for row in rows):
        return [row[0].strip() for row in rows]
    raise ValueError("For a CSV with several columns, label the text column Comments, Response, Text, or Feedback.")


composer = st.container()
with composer:
    submission = st.chat_input(
        "Paste feedback from your professor or attach a file",
        key=f"feedback_{st.session_state.get('composer_version', 0)}",
        accept_file=True,
        file_type=["txt", "md", "csv"],
        max_chars=50_000,
        max_upload_size=1,
    )
    st.caption("To include your work, add My submission: on a new line, then paste an excerpt. Attach TXT, Markdown, or CSV files containing feedback.")
    st.caption("OpenAI receives a redacted excerpt of your feedback and any work you include. Remove private details before submitting.")
    with st.expander("Upload a file directly"):
        direct_attachment = st.file_uploader(
            "Choose a TXT, Markdown, or CSV file",
            type=["txt", "md", "csv"],
            key=f"direct_{st.session_state.get('composer_version', 0)}",
        )
        submit_attachment = st.button("Analyze file", disabled=direct_attachment is None)
    use_sample = st.button("Try ArgRewrite feedback", type="tertiary")
    st.caption("[Published sample source · ArgRewrite V.2, Appendix D.2](https://arxiv.org/html/2206.01677#A4.SS2)")

if submission is not None or use_sample or submit_attachment:
    st.session_state.pop("analysis", None)
    st.session_state.pop("agent_report", None)
    st.session_state.pop("review_id", None)
    st.session_state.pop("submitted", None)
    try:
        work_excerpt = ""
        attachments = []
        if use_sample:
            # Paraphrase of the published writing instructor feedback in Appendix D.2.
            comments = [
                "Your essay stays focused on the prompt and supports its claims, though the evidence is sometimes general.",
                "Make your position on self-driving cars explicit and reorganize the ideas so the argument is easier to follow.",
                "Add a rebuttal that responds to an opposing view.",
            ]
        elif submit_attachment:
            attachments = [direct_attachment]
            comments = attachment_comments(direct_attachment)
        else:
            feedback_text, *work = re.split(
                r"(?im)^My submission:[ \t]*", submission.text or "", maxsplit=1
            )
            work_excerpt = work[0].strip() if work else ""
            comments = text_comments(feedback_text)
            attachments = submission.files or []
            for attachment in attachments:
                comments.extend(attachment_comments(attachment))
        comments = validate_comments(comments)
        with st.spinner("Reviewing feedback…"):
            try:
                analysis = analyze_feedback(comments, analyzer=transformer_analyzer())
            except Exception:
                analysis = analyze_feedback(comments, analyzer=RuleBasedSentimentAnalyzer())
        st.session_state.analysis = analysis
        redacted_work, _ = redact_pii(work_excerpt)
        submitted = {
            "files": [redact_pii(Path(file.name).name)[0] for file in attachments],
            "draft": redacted_work,
        }
        st.session_state.submitted = submitted
        st.session_state.review_id = save_review(analysis, submitted)
        if os.getenv("OPENAI_API_KEY"):
            try:
                with st.spinner("Writing your reply…"):
                    comments = list(dict.fromkeys(row.redacted_feedback for row in analysis.comments))
                    report = generate_report(json.dumps({
                        "comments": comments[:12],
                        "submission_excerpt": redacted_work[:4000],
                    }))
                with closing(history_connection()) as connection, connection:
                    connection.execute(
                        "UPDATE reviews SET report = ? WHERE id = ?",
                        (json.dumps(report), st.session_state.review_id),
                    )
                st.session_state.agent_report = report
            except Exception:
                st.info("The AI reply is unavailable. Here are local suggestions.")
    except UnicodeDecodeError:
        st.error("Save your attachment as UTF-8 and try again.")
    except (ValueError, csv.Error) as exc:
        st.error(str(exc))

with st.sidebar:
    st.header("Chat history")
    st.button("New chat", on_click=new_chat, width="stretch")
    with closing(history_connection()) as connection:
        reviews = connection.execute("SELECT id, created, analysis FROM reviews ORDER BY id DESC").fetchall()
    if not reviews:
        st.caption("Your feedback reviews will appear here.")
    for review_id, created, payload in reviews:
        plan = json.loads(payload)["action_plan"]
        topic = plan[0]["theme"] if plan and plan[0]["theme"] != "Other" else "Feedback review"
        date = datetime.fromisoformat(created).strftime("%b %d, %I:%M %p")
        st.button(
            f"{topic} · {date}",
            key=f"review_{review_id}",
            type="primary" if review_id == st.session_state.get("review_id") else "tertiary",
            on_click=open_review,
            args=(review_id,),
            width="stretch",
        )

def student_steps(comment: str) -> list[str]:
    normalized = comment.casefold()
    rules = [
        (r"\b(deadlines?|due dates?|same day|workload|overwhelmed)\b",
         "List the tasks and due dates, then choose the smallest step you can finish today. If deadlines conflict, ask the instructor which task to prioritize."),
        (r"\b(broken|won.t load|access denied|can.t access|error message)\b",
         "Record the page or link and the exact error. Send those details to course support and ask for an alternate way to access the material."),
        (r"\b(grades?|grading|rubric|marks?)\b",
         "Compare the returned work with the rubric. Bring one specific criterion or example to office hours and ask what a stronger response would look like."),
        (r"\b(rushed|too fast|pace|fell behind)\b",
         "Mark the first point where you lost track. Revisit that portion and bring one question or practice attempt to office hours."),
        (r"\b(unclear|confus\w*|don.t understand|didn.t understand|instructions|examples?)\b",
         "Pick the exact instruction or concept you could not follow. Show what you tried and ask for one worked example or clarification."),
    ]
    steps = [step for pattern, step in rules if re.search(pattern, normalized)]
    return steps[:2] or [
        "Pick one concrete detail from this comment. If something helped, reuse it in your next study session. If it blocked you, describe where you got stuck and ask for help with that step."
    ]


analysis = st.session_state.get("analysis")
report = st.session_state.get("agent_report")
if analysis:
    submitted = st.session_state.get("submitted", {})
    with st.chat_message("user"):
        st.markdown("**Your feedback**")
        if submitted.get("files"):
            st.caption("Attachments: " + ", ".join(submitted["files"]))
        st.write("\n\n".join(item.redacted_feedback for item in analysis.comments))
        if submitted.get("draft"):
            with st.expander("Your submission excerpt"):
                st.text(submitted["draft"])
if analysis and report:
    formatted = re.sub(
        r"(?im)^[ \t]*(?:#{1,6}[ \t]*)?(?:\*\*)?(Main points|Ways to take action)"
        r"(?:\*\*)?[ \t]*:?(?:\*\*)?[ \t]*",
        lambda match: f"\n\n### {match[1]}\n\n",
        report["report"],
    )
    st.chat_message("assistant").markdown(formatted.strip())
elif analysis:
    reply = st.chat_message("assistant")
    reply.subheader("Main points")
    selected = list(dict.fromkeys(item.redacted_feedback for item in analysis.comments))[:3]
    reply.caption("Highlights from the first three distinct comments.")
    for comment in selected:
        reply.text(f"• {comment}")

    reply.subheader("Ways to take action")
    for index, comment in enumerate(selected, 1):
        with reply.container(border=True):
            st.markdown(f"**For point {index}**")
            st.markdown("\n".join(f"{number}. {step}" for number, step in enumerate(student_steps(comment), 1)))

if analysis:
    with st.expander("Analysis details"):
        counts = analysis.sentiment_counts
        st.caption(f"{counts['positive']} positive · {counts['neutral']} neutral · {counts['negative']} negative")
        st.caption(f"{analysis.backend} · Average confidence {analysis.average_confidence:.1%}")
        rows = [
            {
                "Redacted feedback": item.redacted_feedback,
                "Sentiment": item.sentiment.title(),
                "Confidence": item.confidence,
                "Themes": ", ".join(item.themes),
            }
            for item in analysis.comments
        ]
        results = pd.DataFrame(rows)
        st.dataframe(results, width="stretch", hide_index=True)
        st.download_button("Download analyzed CSV", results.to_csv(index=False), "feedback_analysis.csv", "text/csv")

        if report:
            st.json({"model": report["model"], "tool_calls": report["tool_audit"]})
