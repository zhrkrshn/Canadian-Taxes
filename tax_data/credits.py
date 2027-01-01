"""Federal credit amounts that depend on net income (line 23600)."""


def basic_personal_amount(net_income, data):
    """Line 30000. The supplement phases out in a straight line between
    BPA_PHASE_OUT_START and BPA_PHASE_OUT_END."""
    start, end = data.BPA_PHASE_OUT_START, data.BPA_PHASE_OUT_END
    if net_income <= start:
        return float(data.BPA_MAX)
    if net_income >= end:
        return float(data.BPA_BASE)
    reduction = data.BPA_SUPPLEMENT * (net_income - start) / (end - start)
    supplement = max(0.0, data.BPA_SUPPLEMENT - reduction)
    return round(min(data.BPA_BASE + supplement, data.BPA_MAX), 2)


def age_amount(net_income, data):
    """Line 30100, for people 65 or older at the end of the year."""
    over = max(0.0, net_income - data.AGE_AMOUNT_THRESHOLD)
    return round(max(0.0, data.AGE_AMOUNT - over * data.AGE_AMOUNT_REDUCTION_RATE), 2)


def medical_expense_floor(net_income, data):
    """The amount subtracted from medical expenses on line 33099: the lesser of
    MEDICAL_EXPENSE_NET_INCOME_CEILING and 3% of net income."""
    return round(min(data.MEDICAL_EXPENSE_NET_INCOME_CEILING,
                     max(0.0, net_income) * data.MEDICAL_EXPENSE_NET_INCOME_RATE), 2)


def credit_value(total_amounts, data):
    """Line 33800: total of the credit amounts times the credit rate."""
    return round(total_amounts * data.NON_REFUNDABLE_CREDIT_RATE, 2)
