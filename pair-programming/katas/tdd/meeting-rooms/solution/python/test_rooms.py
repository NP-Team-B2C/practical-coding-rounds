"""The kata's test list as unit tests, in the order they were written. Run: python -m unittest -v"""
import unittest

from rooms import RoomBooker


class RoomBookerTest(unittest.TestCase):
    def setUp(self):
        self.office = RoomBooker({"Atlas": 4, "Birch": 8, "Cedar": 8, "Dome": 12})

    def test_books_a_free_room(self):
        self.assertEqual(RoomBooker({"Atlas": 4}).book(540, 600, 3), ("b1", "Atlas"))

    def test_skips_rooms_that_are_too_small(self):
        self.assertIsNone(RoomBooker({"Atlas": 4}).book(540, 600, 5))

    def test_overlapping_meeting_goes_elsewhere(self):
        self.office.book(540, 600, 3)
        self.assertEqual(self.office.book(570, 630, 3), ("b2", "Birch"))

    def test_back_to_back_meetings_share_a_room(self):
        self.office.book(540, 600, 3)
        self.assertEqual(self.office.book(600, 660, 3), ("b2", "Atlas"))

    def test_smallest_room_that_fits_wins(self):
        self.assertEqual(self.office.book(540, 600, 6), ("b1", "Birch"))

    def test_same_size_rooms_go_by_name(self):
        self.office.book(540, 600, 6)
        self.assertEqual(self.office.book(540, 600, 6), ("b2", "Cedar"))

    def test_uses_the_next_smallest_when_busy(self):
        self.office.book(540, 600, 6)
        self.office.book(540, 600, 6)
        self.assertEqual(self.office.book(540, 600, 6), ("b3", "Dome"))

    def test_rejects_bad_times_and_group_sizes(self):
        for start, end, people in [(600, 600, 2), (600, 540, 2), (540, 600, 0)]:
            with self.subTest(start=start, end=end, people=people), self.assertRaises(ValueError):
                self.office.book(start, end, people)

    def test_cancel_frees_the_room(self):
        booking_id, _ = self.office.book(540, 600, 3)
        self.assertTrue(self.office.cancel(booking_id))
        self.assertEqual(self.office.book(540, 600, 3), ("b2", "Atlas"))

    def test_cancel_twice_returns_false(self):
        booking_id, _ = self.office.book(540, 600, 3)
        self.office.cancel(booking_id)
        self.assertFalse(self.office.cancel(booking_id))

    def test_ids_are_not_reused(self):
        booking_id, _ = self.office.book(540, 600, 3)
        self.office.cancel(booking_id)
        self.assertEqual(self.office.book(540, 600, 3)[0], "b2")

    def test_bookings_for_lists_a_room_in_time_order(self):
        self.office.book(660, 720, 3)
        self.office.book(540, 600, 3)
        self.assertEqual(self.office.bookings_for("Atlas"), [(540, 600, "b2"), (660, 720, "b1")])


if __name__ == "__main__":
    unittest.main()
