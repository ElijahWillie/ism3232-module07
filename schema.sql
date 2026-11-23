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
    class_id TEXT NOT NULL,
    booking_id TEXT NOT NULL,
    new_value TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Waiting'
);

INSERT OR IGNORE INTO classes (class_id, name, day, time, spots_left) VALUES
('C1', 'Yoga', 'Monday', '10:00 AM', 10),
('C2', 'Pilates', 'Tuesday', '11:00 AM', 8),
('C3', 'Zumba', 'Wednesday', '6:00 PM', 12),
('C4', 'Spin Class', 'Thursday', '5:00 PM', 15),
('C5', 'Kickboxing', 'Friday', '7:00 PM', 10);

INSERT OR IGNORE INTO bookings (booking_id, member, class_id, status) VALUES
('B1', 'Alice', 'C1', 'confirmed'),
('B2', 'Bob', 'C2', 'confirmed'),
('B3', 'Charlie', 'C3', 'cancelled'),
('B4', 'David', 'C4', 'confirmed'),
('B5', 'Eve', 'C5', 'confirmed');