"""Nightly reconciliation between our payments and the payment processor's settlement file.

Rules (from the finance team):
1. A payment is settled when the processor's file has a line with the same payment id AND the same amount.
   A line with the same id but a different amount is a mismatch: the payment is still unsettled.
2. The merchant fee is amount x rate / 100, in whole cents, rounded half up (0.5 cent goes up).
   Rates come from the merchant contract as text, for example "2.9".
"""

from fractions import Fraction


def find_unsettled(payments, settlements):
    """Ids of the payments with no matching settlement, in the order of `payments`.

    payments and settlements are lists of dicts: {"payment_id": str, "amount_cents": int}.
    Settlement pairs are indexed for fast lookups, even for large files.
    """
    settlement_pairs = {(s["payment_id"], s["amount_cents"]) for s in settlements}
    return [
        p["payment_id"]
        for p in payments
        if (p["payment_id"], p["amount_cents"]) not in settlement_pairs
    ]


def merchant_fee_cents(amount_cents, rate_percent):
    """Calculate the fee in whole cents using the contract rate as text.

    Fractions keep the rate exact. A remainder of at least half a cent rounds
    away from zero: for example, 2.5 cents becomes 3 cents.
    """
    fee_cents = amount_cents * Fraction(rate_percent) / 100
    whole_cents, remainder = divmod(abs(fee_cents.numerator), fee_cents.denominator)
    if remainder * 2 >= fee_cents.denominator:
        whole_cents += 1
    return -whole_cents if fee_cents < 0 else whole_cents


if __name__ == "__main__":
    payments = [{"payment_id": "p1", "amount_cents": 1000}, {"payment_id": "p2", "amount_cents": 2500},
                {"payment_id": "p3", "amount_cents": 700}]
    settlements = [{"payment_id": "p1", "amount_cents": 1000}, {"payment_id": "p2", "amount_cents": 2400}]
    print("unsettled:", find_unsettled(payments, settlements))
    print("fee on 250 cents at 1%:", merchant_fee_cents(250, "1"))
