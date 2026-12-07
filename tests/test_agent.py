import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import NorthlineFitness


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Jodie", "Be friendly.", NorthlineFitness(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_booking", {"booking_id": "K501"}),
            {"text": "Your booking K501 is booked for HIIT on Tuesday."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Am I booked? My booking is K501")
    assert (
        bot.history[1]["content"]
        == "Booking K501 is booked for C12 HIIT on Tuesday at 6:30 PM."
    )


def test_made_up_booking_id_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_booking_move",
                {"booking_id": "K501", "new_class_id": "C10"},
            ),
            {"text": "What is your booking ID?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Can you change my class to C10?")
    assert database.waiting_requests(bot.tools.db_file) == []
    assert database.find_booking(bot.tools.db_file, "K501")["class_id"] == "C12"


def test_handoff_words_never_reach_the_model_or_the_history(tmp_path):
    model = FakeModel([{"text": "This should never be said."}])
    bot = make_bot(tmp_path, model)
    reply = bot.respond("My arm hurts from a workout, can you help me figure out why?")
    assert reply == "I can't help with that here. I'm passing you to a human agent."
    assert model.calls == 0
    assert bot.history == [
        {
            "role": "user",
            "content": "(This message was passed to a human agent and not saved.)",
        },
        {"role": "assistant", "content": reply},
    ]


def test_silent_model_falls_back_to_keywords(tmp_path):
    bot = make_bot(tmp_path, FallbackModel(SilentModel(), KeywordModel()))
    reply = bot.respond("Which classes are on Monday?")
    assert reply == (
        "Classes on Monday: C10 Spin at 6:00 PM (4 spots left); "
        "C11 Yoga at 7:00 AM (10 spots left)."
    )
