"""Web interface.  Run with:  streamlit run ui.py"""
from decimal import Decimal

import pandas as pd
import streamlit as st

from app import llm
from app.engine import MAX_CLARIFY_ROUNDS, ask

EXAMPLES = "Try: Top 5 customers · Total sales · How many orders were cancelled?"
OTHER = "Something else"


def to_table(columns: list[str], rows: list[tuple]) -> pd.DataFrame:
    names = []
    for name in columns:  # the table widget needs unique column names
        names.append(name if name not in names else f"{name}_{len(names) + 1}")
    values = [[float(v) if isinstance(v, Decimal) else v for v in row] for row in rows]
    return pd.DataFrame(values, columns=names)


def run_step() -> None:
    """Call the engine with what we know so far and keep the result."""
    state = st.session_state
    try:
        with st.spinner("Thinking..."):
            state.result = ask(state.question, state.provider, state.answers, state.rounds)
        state.error = ""
    except Exception as error:
        state.result = None
        state.error = f"{type(error).__name__}: {str(error)[:300]}"


def show_clarifications(items) -> None:
    st.info("I need a bit more detail before I run anything.")
    with st.form(f"clarify_{st.session_state.rounds}"):
        replies = []
        for index, item in enumerate(items):
            key = f"{st.session_state.turn}_{st.session_state.rounds}_{index}"
            choice = st.radio(item.question, item.options + [OTHER], index=None, key=f"radio_{key}")
            typed = st.text_input("If something else, type it here", key=f"text_{key}")
            replies.append((item.question, typed.strip() or (choice if choice != OTHER else None)))
        if st.form_submit_button("Continue", type="primary"):
            if all(reply for _, reply in replies):
                st.session_state.answers += replies
                st.session_state.rounds += 1
                run_step()
                st.rerun()
            else:
                st.warning("Please answer every question.")


def show_answer(result) -> None:
    answer = result.answer
    for asked, reply in st.session_state.answers:
        st.caption(f"{asked} → **{reply}**")
    if answer.status == "cannot_answer":
        st.warning(answer.explanation)
        return
    st.success(answer.explanation)
    for assumption in answer.assumptions:
        st.caption(f"Assumed: {assumption}")
    if result.fixes:
        st.caption(f"The query was corrected {result.fixes} time(s).")
    table = to_table(result.columns, result.rows)
    st.dataframe(table, hide_index=True)
    st.download_button("Download CSV", table.to_csv(index=False), "results.csv", "text/csv")
    with st.expander("Generated SQL", expanded=True):
        st.code(answer.sql, language="sql")


def main() -> None:
    st.set_page_config(page_title="Text to SQL", page_icon="🔎")
    state = st.session_state
    for key, default in {"result": None, "error": "", "answers": [], "rounds": 0, "question": "", "turn": 0}.items():
        state.setdefault(key, default)

    st.title("Ask your database")
    st.caption("Ask in English. If the question is unclear, you will be asked first.")
    st.sidebar.selectbox("AI provider", list(llm.DEFAULT_MODELS), index=1, key="provider")

    with st.form("ask"):
        question = st.text_input("Your question", placeholder="Top 5 customers")
        submitted = st.form_submit_button("Ask", type="primary")
    st.caption(EXAMPLES)

    if submitted and question.strip():
        state.question, state.answers, state.rounds = question.strip(), [], 0
        state.turn += 1
        run_step()

    if state.error:
        st.error(state.error)
    elif state.result:
        answer = state.result.answer
        if answer.status == "needs_clarification" and state.rounds <= MAX_CLARIFY_ROUNDS:
            show_clarifications(answer.clarifications)
        else:
            show_answer(state.result)


main()
