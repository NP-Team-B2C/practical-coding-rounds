"""Money helpers. Amounts are integer cents; never use floats for money."""


def round_half_up(numerator: int, denominator: int) -> int:
    """Divide two integers and round half away from zero (2.5 -> 3, -2.5 -> -3)."""
    if denominator <= 0:
        raise ValueError("denominator must be positive")
    sign = -1 if numerator < 0 else 1
    q, r = divmod(abs(numerator), denominator)
    if r * 2 >= denominator:
        q += 1
    return sign * q


def percent_of(amount_cents: int, percent: int) -> int:
    """`percent`% of an amount, rounded half up to the cent."""
    return round_half_up(amount_cents * percent, 100)


def to_dollars(amount_cents: int) -> str:
    """1234 -> '12.34', -50 -> '-0.50'. Used for exports and messages."""
    sign = "-" if amount_cents < 0 else ""
    whole, cents = divmod(abs(amount_cents), 100)
    return f"{sign}{whole}.{cents:02d}"


def format_usd(amount_cents: int) -> str:
    """1234567 -> '$12,345.67', -50 -> '-$0.50'."""
    sign = "-" if amount_cents < 0 else ""
    whole, cents = divmod(abs(amount_cents), 100)
    return f"{sign}${whole:,}.{cents:02d}"
