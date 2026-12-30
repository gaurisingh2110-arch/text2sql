"""Click through the web page with a pretend engine."""
from streamlit.testing.v1 import AppTest

from app import engine
from app.models import Clarification, SQLAnswer


def fake_ask(question, provider="groq", answers=None, rounds=0):
    if not answers:
        answer = SQLAnswer(
            status="needs_clarification", sql="", explanation="", assumptions=[],
            clarifications=[Clarification(question="Top by what?", options=["Spend", "Orders"])],
        )
        return engine.Result(answer)
    answer = SQLAnswer(
        status="ready", sql="SELECT 1", explanation="Done", assumptions=[], clarifications=[]
    )
    return engine.Result(answer, ["name"], [("Diya",)])


def test_question_clarification_result(monkeypatch):
    monkeypatch.setattr(engine, "ask", fake_ask)
    page = AppTest.from_file("../ui.py", default_timeout=30).run()
    page.text_input[0].input("top customers")
    page.button[0].click().run()
    assert page.radio[0].label == "Top by what?"

    page.radio[0].set_value("Spend")
    page.button[1].click().run()
    assert not page.exception
    assert page.success[0].value == "Done"
    assert page.dataframe[0].value["name"].tolist() == ["Diya"]
