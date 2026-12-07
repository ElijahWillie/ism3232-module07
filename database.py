# database.py
# Author: [Your Name]

import sqlite3


# ---------- your base code ----------


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS bookings")
    conn.execute("DROP TABLE IF EXISTS classes")
    conn.commit()
    conn.close()
    create_tables(db_file)


def find_classes_on(db_file, day):
    """Every class on one day, like 'Monday'. The day must match exactly."""
    return query_all(
        db_file, "SELECT * FROM classes WHERE day = ? ORDER BY class_id", (day,)
    )


def find_class(db_file, class_id):
    """One class by its exact ID, or None."""
    return query_one(db_file, "SELECT * FROM classes WHERE class_id = ?", (class_id,))


def find_booking(db_file, booking_id):
    """One booking by its exact ID, or None."""
    return query_one(
        db_file, "SELECT * FROM bookings WHERE booking_id = ?", (booking_id,)
    )


def find_request(db_file, number):
    """One change request by its number, or None."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Every change request still waiting for staff, oldest first."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number",
    )


def list_requests(db_file):
    """Every change request, newest first, for the Staff tab."""
    return query_all(db_file, "SELECT * FROM change_requests ORDER BY number DESC")


def all_bookings(db_file):
    """Every booking, in booking ID order."""
    return query_all(db_file, "SELECT * FROM bookings ORDER BY booking_id")


def add_request(db_file, booking_id, new_class_id):
    """File a waiting request to move a booking. Changes no booking. Returns the request number."""
    return change(
        db_file,
        "INSERT INTO change_requests (booking_id, new_class_id, status) VALUES (?, ?, 'waiting')",
        (booking_id, new_class_id),
    )


def decide_request(db_file, number, approve):
    """Staff only: approve or reject a waiting request.

    Approving sets bookings.class_id to the request's new_class_id.
    Rejecting changes no booking. Returns False if there is no waiting
    request with that number.
    """
    request = find_request(db_file, number)
    if request is None or request["status"] != "waiting":
        return False
    if approve:
        change(
            db_file,
            "UPDATE bookings SET class_id = ? WHERE booking_id = ?",
            (request["new_class_id"], request["booking_id"]),
        )
    new_status = "approved" if approve else "rejected"
    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        (new_status, number),
    )
    return True


def approve_request(db_file, number):
    """Staff only: approve a waiting request, which moves the booking. Returns a sentence."""
    if decide_request(db_file, number, approve=True):
        return f"Request {number} was approved."
    return f"Request {number} is not waiting, so nothing changed."


def reject_request(db_file, number):
    """Staff only: reject a waiting request. The booking stays as it is. Returns a sentence."""
    if decide_request(db_file, number, approve=False):
        return f"Request {number} was rejected."
    return f"Request {number} is not waiting, so nothing changed."


def bookings_by_status(db_file):
    """Return how many bookings have each status."""
    sql = "SELECT status, COUNT(*) AS bookings FROM bookings GROUP BY status ORDER BY status"
    return query_all(db_file, sql)


def set_spots_left(db_file, class_id, spots_left):
    """Set how many spots are left in one class."""
    change(
        db_file,
        "UPDATE classes SET spots_left = ? WHERE class_id = ?",
        (spots_left, class_id),
    )


def class_ids(db_file):
    """Return every class ID, in order, for the edit form's dropdown."""
    rows = query_all(db_file, "SELECT class_id FROM classes ORDER BY class_id")
    return [row["class_id"] for row in rows]
