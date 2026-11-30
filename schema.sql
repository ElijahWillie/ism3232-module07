-- schema.sql
-- Northline Fitness Studio

CREATE TABLE IF NOT EXISTS classes (
    class_id TEXT PRIMARY KEY,
    name TEXT,
    day TEXT,
    time TEXT,
    spots_left INTEGER
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id TEXT PRIMARY KEY,
    member TEXT,
    class_id TEXT,
    status TEXT
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id TEXT,
    new_class_id TEXT,
    status TEXT DEFAULT 'waiting'
);

INSERT OR IGNORE INTO classes VALUES
    ('C10', 'Spin', 'Monday', '6:00 PM', 4),
    ('C11', 'Yoga', 'Monday', '7:00 AM', 10),
    ('C12', 'HIIT', 'Tuesday', '6:30 PM', 6),
    ('C13', 'Pilates', 'Wednesday', '9:00 AM', 8),
    ('C14', 'Spin', 'Thursday', '6:00 PM', 0),
    ('C15', 'Strength', 'Friday', '5:30 PM', 5),
    ('C16', 'Yoga', 'Saturday', '10:00 AM', 12);

INSERT OR IGNORE INTO bookings VALUES
    ('K500', 'Sam Ortiz', 'C10', 'booked'),
    ('K501', 'Priya Shah', 'C12', 'booked'),
    ('K502', 'Jordan Lee', 'C13', 'cancelled');