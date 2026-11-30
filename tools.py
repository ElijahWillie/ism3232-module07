"""The tools Jodie can use for Northline Fitness Studio.

Lookup tools only read. The change tool only files a request; staff approve
or reject it on the Staff tab, and only approving changes the booking.
Every tool checks its arguments and returns a plain sentence.
"""

import re

import database

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
BOOKING_ID = re.compile(r"^K\d+$")
CLASS_ID = re.compile(r"^C\d+$")
CHANGE_TOOLS = ["request_booking_move"]


class NorthlineFitness:
    """The tools for one Northline Fitness Studio database."""

    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        """The tools the model may call."""
        return [
            self.classes_on,
            self.look_up_booking,
            self.request_booking_move,
            self.check_request,
        ]

    def classes_on(self, day):
        """List the classes on one day of the week.

        Args:
            day: A day of the week, like Monday.
        """
        day = str(day).strip().capitalize()
        if day not in DAYS:
            return "Days look like Monday."
        classes = database.find_classes_on(self.db_file, day)
        if not classes:
            return f"There are no classes on {day}."
        parts = [
            f"{c['class_id']} {c['name']} at {c['time']} ({c['spots_left']} spots left)"
            for c in classes
        ]
        return f"Classes on {day}: " + "; ".join(parts) + "."

    def look_up_booking(self, booking_id):
        """Look up one booking to see its class and whether it stands.

        Args:
            booking_id: The booking ID, like K500. Class IDs start with C and are not booking IDs.
        """
        booking_id = str(booking_id).strip().upper()
        if not BOOKING_ID.match(booking_id):
            return "Booking IDs look like K500."
        booking = database.find_booking(self.db_file, booking_id)
        if booking is None:
            return f"There is no booking {booking_id}."
        found = database.find_class(self.db_file, booking["class_id"])
        if found is None:
            return f"Booking {booking_id} is {booking['status']} for class {booking['class_id']}."
        return (
            f"Booking {booking_id} is {booking['status']} for {found['class_id']} "
            f"{found['name']} on {found['day']} at {found['time']}."
        )

    def request_booking_move(self, booking_id, new_class_id):
        """Ask staff to move a booking to a different class. Staff approve or reject it.

        Args:
            booking_id: The customer's booking ID, like K501.
            new_class_id: The class to move to, like C10.
        """
        booking_id = str(booking_id).strip().upper()
        new_class_id = str(new_class_id).strip().upper()
        if not BOOKING_ID.match(booking_id):
            return "Booking IDs look like K500."
        if not CLASS_ID.match(new_class_id):
            return "Class IDs look like C10."
        booking = database.find_booking(self.db_file, booking_id)
        if booking is None:
            return f"There is no booking {booking_id}."
        if booking["status"] != "booked":
            return f"Booking {booking_id} is {booking['status']}, so it can't be moved."
        new_class = database.find_class(self.db_file, new_class_id)
        if new_class is None:
            return f"There is no class {new_class_id}."
        if booking["class_id"] == new_class_id:
            return f"Booking {booking_id} is already in class {new_class_id}."
        if new_class["spots_left"] <= 0:
            return f"Class {new_class_id} is full."
        number = database.add_request(self.db_file, booking_id, new_class_id)
        return f"Request {number} to move booking {booking_id} to class {new_class_id} is waiting for staff."

    def check_request(self, number):
        """Check what staff decided about one booking move request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        booking_id = request["booking_id"]
        if request["status"] == "waiting":
            return f"Request {number} for booking {booking_id} is waiting for staff."
        return f"Request {number} for booking {booking_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Run one tool by name. The only way the model's tool calls reach the tools.

        For the change tool, every argument must be something the customer
        actually typed, so a made-up booking ID or class ID never reaches
        the database.
        """
        tools = {tool.__name__: tool for tool in self.tool_list()}
        if name not in tools:
            return f"There is no tool named {name}."
        if not isinstance(arguments, dict):
            return f"The arguments for {name} were not understood."
        if name in CHANGE_TOOLS:
            for value in arguments.values():
                if not customer_said(value, history):
                    return f"The customer never gave {value}. Ask them for it first."
        try:
            return tools[name](**arguments)
        except TypeError:
            return f"The arguments for {name} were not understood."


def customer_said(value, history):
    """True if the value appears as a whole word in one of the customer's messages."""
    value = str(value).strip()
    if value == "":
        return False
    pattern = r"\b" + re.escape(value) + r"\b"
    for message in history:
        if message["role"] == "user" and re.search(
            pattern, message["content"], re.IGNORECASE
        ):
            return True
    return False
