import sqlite3

import database


def make_db(tmp_path):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def count_rows(db_file, table):
    with sqlite3.connect(db_file) as conn:
        return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert count_rows(db_file, "classes") == 7
    assert count_rows(db_file, "bookings") == 3
    assert count_rows(db_file, "change_requests") == 0


def test_find_booking_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_booking(db_file, "K500")["member"] == "Sam Ortiz"
    assert database.find_booking(db_file, "k500") is None
    assert database.find_booking(db_file, " K500") is None
    assert database.find_booking(db_file, "K5") is None


def test_find_classes_on_returns_only_that_day(tmp_path):
    db_file = make_db(tmp_path)
    classes = database.find_classes_on(db_file, "Monday")
    assert [c["class_id"] for c in classes] == ["C10", "C11"]
    assert database.find_classes_on(db_file, "Sunday") == []


def test_add_request_changes_no_booking(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_request(db_file, "K501", "C10")
    assert database.find_request(db_file, number)["status"] == "waiting"
    assert database.find_booking(db_file, "K501")["class_id"] == "C12"


def test_approving_a_request_moves_the_booking(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_request(db_file, "K501", "C10")
    assert database.decide_request(db_file, number, approve=True)
    assert database.find_booking(db_file, "K501")["class_id"] == "C10"
    assert database.find_request(db_file, number)["status"] == "approved"


def test_rejecting_a_request_leaves_the_booking(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_request(db_file, "K501", "C10")
    assert database.decide_request(db_file, number, approve=False)
    assert database.find_booking(db_file, "K501")["class_id"] == "C12"
    assert database.find_request(db_file, number)["status"] == "rejected"


def test_a_request_can_only_be_decided_once(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_request(db_file, "K501", "C10")
    database.decide_request(db_file, number, approve=False)
    assert not database.decide_request(db_file, number, approve=True)
    assert database.find_booking(db_file, "K501")["class_id"] == "C12"
    assert not database.decide_request(db_file, 999, approve=True)


def test_bookings_by_status_counts_each_status(tmp_path):
    db_file = make_db(tmp_path)
    assert database.bookings_by_status(db_file) == [
        {"status": "booked", "bookings": 2},
        {"status": "cancelled", "bookings": 1},
    ]


def test_set_spots_left_changes_only_that_class(tmp_path):
    db_file = make_db(tmp_path)
    database.set_spots_left(db_file, "C14", 3)
    assert database.find_class(db_file, "C14")["spots_left"] == 3
    assert database.find_class(db_file, "C10")["spots_left"] == 4


def test_class_ids_lists_every_class(tmp_path):
    db_file = make_db(tmp_path)
    assert database.class_ids(db_file) == [
        "C10",
        "C11",
        "C12",
        "C13",
        "C14",
        "C15",
        "C16",
    ]


def test_reset_database_brings_back_the_sample_data(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_request(db_file, "K501", "C10")
    database.decide_request(db_file, number, approve=True)
    database.set_spots_left(db_file, "C14", 3)
    database.reset_database(db_file)
    assert database.find_booking(db_file, "K501")["class_id"] == "C12"
    assert database.find_class(db_file, "C14")["spots_left"] == 0
    assert count_rows(db_file, "change_requests") == 0


def test_sql_in_an_id_is_treated_as_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_booking(db_file, "K500'; DROP TABLE bookings;--") is None
    assert count_rows(db_file, "bookings") == 3
