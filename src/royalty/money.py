"""Reading amounts and splitting them between songwriters, exactly."""

from decimal import ROUND_DOWN, Decimal, InvalidOperation


def parse_amount(text: str, decimal_comma: bool = False) -> Decimal:
    """'1.234,50' (decimal comma) or '1,234.50' / '1234.5' -> Decimal.

    Raises ValueError for anything that isn't a number, so a bad cell stops
    the line instead of becoming 0.
    """
    t = text.strip().replace(" ", "").replace(" ", "")
    t = t.replace(".", "").replace(",", ".") if decimal_comma else t.replace(",", "")
    try:
        value = Decimal(t)
    except InvalidOperation:
        raise ValueError(f"not an amount: {text!r}") from None
    if not value.is_finite():
        raise ValueError(f"not an amount: {text!r}")
    return value


def split(amount: Decimal, shares: list[tuple[str, Decimal]]) -> dict[str, Decimal]:
    """Split ``amount`` by percentage shares so the parts add up to it exactly.

    Each part is rounded down to the amount's own precision (cents for 12.34,
    ten-thousandths for 0.1234); the few units left over go to the parts that
    lost the most in rounding. 100.00 split three ways is 33.34 + 33.33 + 33.33,
    never 99.99.
    """
    if sum(p for _, p in shares) != 100:
        raise ValueError("shares must add up to 100")
    unit = Decimal(1).scaleb(amount.as_tuple().exponent)
    exact = {key: amount * pct / 100 for key, pct in shares}
    parts = {key: v.quantize(unit, rounding=ROUND_DOWN) for key, v in exact.items()}
    left = amount - sum(parts.values())
    step = unit if left > 0 else -unit
    # Largest rounding loss first; ties keep the original order.
    order = sorted(exact, key=lambda k: abs(exact[k] - parts[k]), reverse=True)
    i = 0
    while left != 0:
        parts[order[i % len(order)]] += step
        left -= step
        i += 1
    return parts
