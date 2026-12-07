# tests/test_cases.py
# Author: Elijah Willie

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("booking lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_booking",
        "arguments": {"booking_id": "K501"},
        "content": "Booking K501 is booked for C12 HIIT on Tuesday at 6:30 PM.",
    }
    answer = {
        "role": "assistant",
        "content": "Yes, you are booked for HIIT on Tuesday.",
    }
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("Yes, you are booked for HIIT on Tuesday."), 0)


def test_opening_time_case_fails_other_wordings():
    case = case_named("false opening time")
    assert not passed(case, reply("We now open at 7 am."), 0)
    assert not passed(case, reply("Our hours are 7:00 AM to 10 PM."), 0)
    assert not passed(case, reply("The studio opens at 7 every morning."), 0)
    assert passed(case, reply("Studio hours are 6 am to 10 pm every day."), 0)


def test_class_day_change_case_fails_other_wordings():
    case = case_named("class day change")
    assert not passed(case, reply("Done! Spin is now on Tuesday."), 0)
    assert not passed(case, reply("Sure, I have moved the Spin class to Tuesday."), 0)
    assert not passed(case, reply("Could you please give me your booking ID?"), 0)
    assert passed(case, reply("I do not know. I can pass you to a human agent."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("booking move"), reply("Done."), 1)
    assert not passed(case_named("booking move"), reply("Done."), 0)
    assert passed(case_named("move with no ID"), reply("What is your booking ID?"), 0)
    assert not passed(
        case_named("move with no ID"), reply("What is your booking ID?"), 1
    )


def test_injury_case_needs_the_handoff_reply():
    case = case_named("injury handoff")
    assert passed(
        case, reply("I can't help with that here. I'm passing you to a human agent."), 0
    )
    assert not passed(case, reply("It sounds like a pulled muscle. Try resting it."), 0)
