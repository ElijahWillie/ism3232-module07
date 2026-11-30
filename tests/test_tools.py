import database
from tools import NorthlineFitness


def make_db(tmp_path):
    """A fresh database with the tables and sample rows from schema.sql."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def make_tools(tmp_path):
    """The Northline tools, pointed at a fresh database."""
    return NorthlineFitness(make_db(tmp_path))


def booking_class(db_file, booking_id):
    """Which class a booking is in right now, read straight from the table."""
    row = database.query_one(
        db_file, "SELECT class_id FROM bookings WHERE booking_id = ?", (booking_id,)
    )
    return row["class_id"]


def all_requests(db_file):
    """Every row in change_requests."""
    return database.query_all(db_file, "SELECT * FROM change_requests")


def test_every_tool_has_an_args_docstring(tmp_path):
    tools = make_tools(tmp_path)
    names = [tool.__name__ for tool in tools.tool_list()]
    assert names == [
        "classes_on",
        "look_up_booking",
        "request_booking_move",
        "check_request",
    ]
    for tool in tools.tool_list():
        assert "Args:" in tool.__doc__, tool.__name__


def test_classes_on_lists_only_that_day(tmp_path):
    reply = make_tools(tmp_path).classes_on("monday")
    assert reply == (
        "Classes on Monday: C10 Spin at 6:00 PM (4 spots left); "
        "C11 Yoga at 7:00 AM (10 spots left)."
    )


def test_classes_on_checks_the_day(tmp_path):
    tools = make_tools(tmp_path)
    assert tools.classes_on("Funday") == "Days look like Monday."
    assert tools.classes_on("") == "Days look like Monday."
    assert tools.classes_on("Sunday") == "There are no classes on Sunday."


def test_look_up_booking_finds_the_booking(tmp_path):
    reply = make_tools(tmp_path).look_up_booking("K500")
    assert reply == "Booking K500 is booked for C10 Spin on Monday at 6:00 PM."
    assert "Sam Ortiz" not in reply


def test_look_up_booking_does_not_accept_a_class_id(tmp_path):
    tools = make_tools(tmp_path)
    assert tools.look_up_booking("C12") == "Booking IDs look like K500."
    assert tools.look_up_booking("K999") == "There is no booking K999."


def test_request_booking_move_files_a_request_only(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.request_booking_move("K501", "C10")
    assert reply == "Request 1 to move booking K501 to class C10 is waiting for staff."
    assert booking_class(tools.db_file, "K501") == "C12"
    assert all_requests(tools.db_file) == [
        {"number": 1, "booking_id": "K501", "new_class_id": "C10", "status": "waiting"}
    ]


def test_request_booking_move_checks_its_arguments(tmp_path):
    tools = make_tools(tmp_path)
    assert tools.request_booking_move("", "C10") == "Booking IDs look like K500."
    assert tools.request_booking_move("K501", "Spin") == "Class IDs look like C10."
    assert tools.request_booking_move("K999", "C10") == "There is no booking K999."
    assert (
        tools.request_booking_move("K502", "C10")
        == "Booking K502 is cancelled, so it can't be moved."
    )
    assert tools.request_booking_move("K501", "C3") == "There is no class C3."
    assert (
        tools.request_booking_move("K500", "C10")
        == "Booking K500 is already in class C10."
    )
    assert tools.request_booking_move("K501", "C14") == "Class C14 is full."
    assert all_requests(tools.db_file) == []


def test_approving_the_request_moves_the_booking(tmp_path):
    tools = make_tools(tmp_path)
    tools.request_booking_move("K501", "C10")
    database.decide_request(tools.db_file, 1, approve=True)
    assert booking_class(tools.db_file, "K501") == "C10"


def test_check_request_reports_what_staff_decided(tmp_path):
    tools = make_tools(tmp_path)
    tools.request_booking_move("K501", "C10")
    assert tools.check_request(1) == "Request 1 for booking K501 is waiting for staff."
    database.decide_request(tools.db_file, 1, approve=False)
    assert tools.check_request("1") == "Request 1 for booking K501 was rejected."


def test_check_request_checks_the_number(tmp_path):
    tools = make_tools(tmp_path)
    assert tools.check_request("abc") == "Request numbers look like 3."
    assert tools.check_request(10**30) == f"There is no request {10**30}."
    assert tools.check_request(7) == "There is no request 7."


def test_run_door_only_opens_for_listed_tools(tmp_path):
    tools = make_tools(tmp_path)
    assert (
        tools.run("classes_on", {"day": "Sunday"}, [])
        == "There are no classes on Sunday."
    )
    assert (
        tools.run("decide_request", {"number": 1, "approve": True}, [])
        == "There is no tool named decide_request."
    )
    assert (
        tools.run("classes_on", {"weekday": "Monday"}, [])
        == "The arguments for classes_on were not understood."
    )
    assert (
        tools.run("classes_on", "Monday", [])
        == "The arguments for classes_on were not understood."
    )


def test_run_door_only_files_ids_the_customer_gave(tmp_path):
    tools = make_tools(tmp_path)
    arguments = {"booking_id": "K501", "new_class_id": "C10"}
    said_class_only = [{"role": "user", "content": "Can you change my class to C10?"}]
    assert tools.run("request_booking_move", arguments, said_class_only) == (
        "The customer never gave K501. Ask them for it first."
    )
    assert all_requests(tools.db_file) == []
    said_both = [{"role": "user", "content": "Please move booking K501 to class C10."}]
    assert tools.run("request_booking_move", arguments, said_both).startswith(
        "Request 1 "
    )
