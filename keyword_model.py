# keyword_model.py
# Author: Elijah Willie


DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def find_booking_id(message):
    """The first word that looks like a booking ID (K and digits), or the whole message."""
    for word in message.replace("?", " ").replace(".", " ").replace(",", " ").split():
        if word.upper().startswith("K") and word[1:].isdigit():
            return word.upper()
    return message


def find_day(text):
    """The first day of the week in the text, like 'Monday', or None."""
    for day in DAYS:
        if day in text:
            return day.capitalize()
    return None


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "booking" in text or "booked" in text:
            return {
                "tool": "look_up_booking",
                "arguments": {"booking_id": find_booking_id(last["content"])},
            }
        day = find_day(text)
        if day is not None:
            return {"tool": "classes_on", "arguments": {"day": day}}
        if "hello" in text:
            return {"text": "Hello! I'm Jodie. How can I help you today?"}
        return {
            "text": "I'm not sure how to help with that. I can list the classes on a day or check a booking."
        }
