import time

import pandas as pd
import streamlit as st

from nl2sql import generate_sql, NL2SQLError
from bq_executor import run_query, QueryRejectedError
from summarizer import summarize

st.set_page_config(page_title="Clickstream Ask-Me-Anything", page_icon="📊", layout="centered")

st.title("📊 Clickstream Ask-Me-Anything")
st.caption(
    "Ask a business question about live clickstream data in plain English. "
    "Gemini writes the SQL, BigQuery runs it, Gemini explains the result."
)

EXAMPLES = [
    "How many purchases happened in the last hour?",
    "What's the top product category by add-to-cart events today?",
    "Which country has the most purchase events?",
    "What percentage of events come from mobile devices?",
]

with st.sidebar:
    st.subheader("Try an example")
    for ex in EXAMPLES:
        if st.button(ex, use_container_width=True):
            st.session_state["question"] = ex

question = st.text_input(
    "Your question",
    key="question",
    placeholder="e.g. How many purchases happened in the last hour?",
)
ask = st.button("Ask", type="primary")

if ask and question.strip():
    with st.spinner("Generating SQL with Gemini..."):
        try:
            sql = generate_sql(question)
        except NL2SQLError as e:
            st.error(f"Couldn't generate a query: {e}")
            st.stop()

    with st.expander("Generated SQL", expanded=False):
        st.code(sql, language="sql")

    with st.spinner("Running on BigQuery..."):
        start = time.time()
        try:
            rows, estimated_bytes = run_query(sql)
        except QueryRejectedError as e:
            st.error(f"Query rejected for safety reasons: {e}")
            st.stop()
        except Exception as e:
            st.error(f"BigQuery error: {e}")
            st.stop()
        elapsed = time.time() - start

    st.caption(
        f"Scanned ~{estimated_bytes / 1024 / 1024:.2f} MB · "
        f"{len(rows)} rows returned · {elapsed:.2f}s"
    )

    if rows:
        with st.spinner("Summarizing with Gemini..."):
            try:
                answer = summarize(question, rows)
            except Exception as e:
                answer = f"(Summary unavailable: {e})"
        st.success(answer)

        with st.expander("Raw results", expanded=False):
            st.dataframe(pd.DataFrame(rows), use_container_width=True)
    else:
        st.info("No matching events found for this question.")
elif ask:
    st.warning("Type a question first.")
