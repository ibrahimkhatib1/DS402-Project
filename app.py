"""Streamlit interface for the Secure Student Feedback Analysis Agent."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from feedback_agent.analysis import (
    RuleBasedSentimentAnalyzer,
    TransformerSentimentAnalyzer,
    analyze_feedback,
    build_agent_snapshot,
)
from feedback_agent.report_agent import generate_report


ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env.local", override=False)

st.set_page_config(page_title="Secure Feedback Agent", page_icon="🧭", layout="wide")
st.title("Secure Student Feedback Analysis Agent")
st.caption("Synthetic classroom demonstration — not for decisions about real students")


@st.cache_resource(show_spinner="Loading the DistilBERT sentiment model…")
def transformer_analyzer() -> TransformerSentimentAnalyzer:
    analyzer = TransformerSentimentAnalyzer()
    analyzer._load()
    return analyzer


def sample_frame() -> pd.DataFrame:
    return pd.read_csv(ROOT / "data" / "student_feedback_sample.csv")


with st.sidebar:
    st.header("Controls")
    use_transformer = st.toggle("Use DistilBERT", value=True)
    st.write("The Transformer runs locally. The OpenAI API is called only when you generate the report.")
    st.divider()
    st.subheader("Security")
    st.write("• Redacts email, phone, and student ID patterns")
    st.write("• Limits each batch to 100 comments")
    st.write("• Gives the report agent only redacted evidence")
    st.write("• Uses a read-only tool")

uploaded = st.file_uploader("Upload a CSV containing a `feedback` column", type=["csv"])
if uploaded:
    frame = pd.read_csv(uploaded)
else:
    frame = sample_frame()

if "feedback" not in frame.columns:
    st.error("The CSV must contain a column named `feedback`.")
    st.stop()

st.subheader("Input feedback")
edited = st.data_editor(frame[["feedback"]], width="stretch", num_rows="dynamic")

if st.button("Analyze feedback", type="primary"):
    comments = edited["feedback"].dropna().astype(str).tolist()
    try:
        if use_transformer:
            try:
                analyzer = transformer_analyzer()
            except Exception as exc:
                st.warning(f"DistilBERT could not load, so the offline fallback is used: {exc}")
                analyzer = RuleBasedSentimentAnalyzer()
        else:
            analyzer = RuleBasedSentimentAnalyzer()
        st.session_state.analysis = analyze_feedback(comments, analyzer=analyzer)
        st.session_state.pop("agent_report", None)
    except Exception as exc:
        st.error(str(exc))

analysis = st.session_state.get("analysis")
if analysis:
    negative, neutral, positive = st.columns(3)
    negative.metric("Negative", analysis.sentiment_counts["negative"])
    neutral.metric("Neutral", analysis.sentiment_counts["neutral"])
    positive.metric("Positive", analysis.sentiment_counts["positive"])
    st.caption(f"Backend: {analysis.backend} | Average confidence: {analysis.average_confidence:.1%}")

    rows = [
        {
            "Redacted feedback": item.redacted_feedback,
            "Sentiment": item.sentiment.title(),
            "Confidence": item.confidence,
            "Themes": ", ".join(item.themes),
            "Redactions": ", ".join(item.redactions) or "None",
        }
        for item in analysis.comments
    ]
    results_frame = pd.DataFrame(rows)
    left, right = st.columns([2, 1])
    with left:
        st.subheader("Comment analysis")
        st.dataframe(results_frame, width="stretch", hide_index=True)
    with right:
        st.subheader("Recurring themes")
        st.bar_chart(pd.Series(analysis.theme_counts, name="Comments"))

    st.subheader("Recommended action plan")
    st.caption("Evidence-linked suggestions for instructor review; they are not automatic decisions.")
    action_rows = [
        {
            "Priority": item.priority,
            "Feedback theme": item.theme,
            "Evidence": item.evidence,
            "Suggested steps": " ".join(f"{index}. {step}" for index, step in enumerate(item.steps, 1)),
        }
        for item in analysis.action_plan
    ]
    st.dataframe(pd.DataFrame(action_rows), width="stretch", hide_index=True)

    st.download_button(
        "Download analyzed CSV",
        results_frame.to_csv(index=False),
        file_name="feedback_analysis.csv",
        mime="text/csv",
    )

    st.subheader("Grounded AI report")
    if not os.getenv("OPENAI_API_KEY"):
        st.info("Configure OPENAI_API_KEY to enable the optional report agent.")
    elif st.button("Generate AI report"):
        try:
            with st.spinner("The report agent is reading the redacted analysis…"):
                st.session_state.agent_report = generate_report(build_agent_snapshot(analysis))
        except Exception as exc:
            st.error(f"The report could not be generated: {exc}")

    if st.session_state.get("agent_report"):
        report = st.session_state.agent_report
        st.markdown(report["report"])
        with st.expander("Execution audit"):
            st.json({"model": report["model"], "tool_calls": report["tool_audit"]})
