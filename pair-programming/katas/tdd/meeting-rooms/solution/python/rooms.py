"""Meeting rooms: one possible result of the TDD kata (see test_rooms.py for the tests)."""


class RoomBooker:
    def __init__(self, rooms):
        self.capacity = dict(rooms)               # room name -> seats
        self.bookings = {}                        # booking id -> (room, start, end)
        self.next_id = 1

    def _free(self, room, start, end):
        return all(r != room or e <= start or end <= s for r, s, e in self.bookings.values())

    def book(self, start, end, people):
        """Returns (booking id, room) or None if no room fits."""
        if end <= start:
            raise ValueError("end must be after start")
        if people < 1:
            raise ValueError("a meeting needs at least one person")
        candidates = sorted((seats, name) for name, seats in self.capacity.items() if seats >= people)
        for _seats, room in candidates:
            if self._free(room, start, end):
                booking_id = f"b{self.next_id}"
                self.next_id += 1
                self.bookings[booking_id] = (room, start, end)
                return booking_id, room
        return None

    def cancel(self, booking_id):
        return self.bookings.pop(booking_id, None) is not None

    def bookings_for(self, room):
        return sorted((s, e, bid) for bid, (r, s, e) in self.bookings.items() if r == room)
