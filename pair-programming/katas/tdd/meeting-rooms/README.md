# TDD kata: meeting rooms

An office needs a small booking service for its meeting rooms. Build it test first, as a pair,
with the ping-pong routine from Chapter 9 of the guide: one person writes a failing test, the
other makes it pass, you refactor together, then swap roles.

There is no starter code and no test file. Use any language and its usual test runner.

## The rules

- The office has rooms with a name and a capacity, for example `{"Atlas": 4, "Birch": 8, "Cedar": 12}`.
- `book(start, end, people)` books a room for `people` people from `start` to `end`, in minutes
  since midnight. A booking covers `[start, end)`: a meeting ending at 600 does not clash with one
  starting at 600.
  - It picks the smallest free room that fits; if two rooms have the same capacity, the first by
    name.
  - It returns a booking id (`"b1"`, `"b2"`, ...) and the room name, or nothing if no room fits.
  - `end` must be after `start`, and `people` must be at least 1: anything else is an error.
- `cancel(booking_id)` frees the room. Cancelling an unknown or already cancelled id returns false.
- `bookings_for(room)` lists that room's bookings in time order, for the screen outside the door.

## A test list to start from

1. With one free room big enough, `book` returns that room.
2. A room too small for the group is not used.
3. A booking that overlaps another in the same room goes to another room, or fails.
4. Back-to-back meetings (one ends at 600, the next starts at 600) can share a room.
5. The smallest room that fits wins.
6. Two rooms of the same size: the first by name wins.
7. If the smallest room is busy, the next smallest is used.
8. `end <= start` and `people < 1` are errors.
9. Cancelling frees the room for a new booking.
10. Cancelling twice returns false the second time.
11. Ids go `b1`, `b2`, ... and are not reused after a cancel.
12. `bookings_for` lists a room's bookings in start-time order.

## Stretch

- Recurring weekly bookings.
- "Find me any 30-minute slot for 6 people between 9:00 and 12:00."
- Rooms that are closed for cleaning between bookings (a 10-minute gap).

A reference solution with its tests is in `solution/python/`. Look at it only after your session.
