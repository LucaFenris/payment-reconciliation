import unittest

from reconcile import find_unsettled, merchant_fee_cents


class FindUnsettledTests(unittest.TestCase):
    def test_matches_both_id_and_amount_preserving_order_and_duplicates(self):
        payments = [
            {"payment_id": "wrong", "amount_cents": 100},
            {"payment_id": "matched", "amount_cents": 200},
            {"payment_id": "missing", "amount_cents": 300},
            {"payment_id": "wrong", "amount_cents": 100},
        ]
        settlements = [
            {"payment_id": "wrong", "amount_cents": 101},
            {"payment_id": "matched", "amount_cents": 201},
            {"payment_id": "matched", "amount_cents": 200},
        ]
        self.assertEqual(find_unsettled(payments, settlements), ["wrong", "missing", "wrong"])

    def test_empty_inputs(self):
        payment = {"payment_id": "p", "amount_cents": 100}
        self.assertEqual(find_unsettled([], [payment]), [])
        self.assertEqual(find_unsettled([payment], []), ["p"])


class MerchantFeeTests(unittest.TestCase):
    def test_half_cent_rounds_up(self):
        for amount, rate, expected in [(250, "1", 3), (50, "1", 1), (3000, "1.15", 35)]:
            with self.subTest(amount=amount, rate=rate):
                self.assertEqual(merchant_fee_cents(amount, rate), expected)

    def test_values_around_half_cent(self):
        for rate, expected in [
            ("0.49999999999999999999999999999", 0),
            ("0.5", 1),
            ("0.50000000000000000000000000001", 1),
        ]:
            with self.subTest(rate=rate):
                self.assertEqual(merchant_fee_cents(100, rate), expected)

    def test_large_amount_and_negative_tie(self):
        self.assertEqual(merchant_fee_cents(100000000000000000000000000050, "1"),
                         1000000000000000000000000001)
        self.assertEqual(merchant_fee_cents(-250, "1"), -3)


if __name__ == "__main__":
    unittest.main()
