"""The kata's test list as unit tests, in the order they were written. Run: python -m unittest -v"""
import unittest

from coupons import Item, cart_total


def book(price=1000, quantity=1):
    return Item("book-1", price, quantity, "books")


def mug(price=500, quantity=1):
    return Item("mug-1", price, quantity, "kitchen")


class CartTotalTest(unittest.TestCase):
    def test_empty_cart_costs_nothing(self):
        self.assertEqual(cart_total([]), 0)

    def test_one_item_costs_its_price(self):
        self.assertEqual(cart_total([book(1000)]), 1000)

    def test_quantity_multiplies_the_price(self):
        self.assertEqual(cart_total([book(1000, quantity=3)]), 3000)

    def test_items_add_up(self):
        self.assertEqual(cart_total([book(1000), mug(500)]), 1500)

    def test_percent_coupon(self):
        self.assertEqual(cart_total([book(2000)], ["PERCENT:10"]), 1800)

    def test_percent_discount_is_rounded_down(self):
        self.assertEqual(cart_total([book(999)], ["PERCENT:15"]), 850)

    def test_fixed_coupon_needs_the_minimum(self):
        self.assertEqual(cart_total([book(2999)], ["FIXED:500:MIN:3000"]), 2999)
        self.assertEqual(cart_total([book(3000)], ["FIXED:500:MIN:3000"]), 2500)

    def test_total_never_goes_below_zero(self):
        self.assertEqual(cart_total([book(3000)], ["FIXED:5000:MIN:0"]), 0)

    def test_only_the_best_cart_coupon_applies(self):
        self.assertEqual(cart_total([book(10000)], ["PERCENT:10", "FIXED:500:MIN:0"]), 9000)
        self.assertEqual(cart_total([book(2000)], ["PERCENT:10", "FIXED:500:MIN:0"]), 1500)

    def test_category_coupon_only_discounts_that_category(self):
        self.assertEqual(cart_total([book(1000), mug(500)], ["CATEGORY:books:20"]), 1300)

    def test_bogo_makes_every_second_unit_free(self):
        self.assertEqual(cart_total([mug(500, quantity=3)], ["BOGO:mug-1"]), 1000)

    def test_category_applies_after_bogo(self):
        self.assertEqual(cart_total([mug(500, quantity=2)], ["CATEGORY:kitchen:10", "BOGO:mug-1"]), 450)

    def test_cart_coupon_applies_after_item_coupons(self):
        self.assertEqual(cart_total([mug(500, quantity=2), book(1000)],
                                    ["BOGO:mug-1", "PERCENT:10"]), 1350)

    def test_unknown_or_malformed_codes_are_errors(self):
        for code in ["TENOFF", "PERCENT:abc", "FIXED:500"]:
            with self.subTest(code=code), self.assertRaises(ValueError):
                cart_total([book()], [code])


if __name__ == "__main__":
    unittest.main()
