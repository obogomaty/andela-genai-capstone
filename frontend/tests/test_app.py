from streamlit.testing.v1 import AppTest


def test_presence_of_button():
    """A user increments the number input, then clicks Add"""
    at = AppTest.from_file("app.py").run()

    assert at.button[0].label == "Congrats!"
