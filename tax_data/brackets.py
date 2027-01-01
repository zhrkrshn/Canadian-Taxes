"""Progressive tax on an amount, given a list of brackets.

A bracket list is a list of (threshold, rate) pairs in increasing order of
threshold. Each rate applies to the portion of the amount above its threshold
and up to the next threshold. The first threshold must be 0.
"""


def check_brackets(brackets):
    if not brackets or brackets[0][0] != 0:
        raise ValueError("The first bracket must start at 0")
    for (lo, _), (hi, _) in zip(brackets, brackets[1:]):
        if hi <= lo:
            raise ValueError("Bracket thresholds must increase")


def bracket_tax(amount, brackets):
    """Tax on `amount`, rounded to the cent."""
    check_brackets(brackets)
    if amount <= 0:
        return 0.0
    tax = 0.0
    for i, (threshold, rate) in enumerate(brackets):
        if amount <= threshold:
            break
        upper = brackets[i + 1][0] if i + 1 < len(brackets) else amount
        tax += (min(amount, upper) - threshold) * rate
    return round(tax, 2)


def marginal_rate(amount, brackets):
    """The rate that applies to the next dollar above `amount`."""
    check_brackets(brackets)
    rate = brackets[0][1]
    for threshold, r in brackets:
        if amount >= threshold:
            rate = r
    return rate
