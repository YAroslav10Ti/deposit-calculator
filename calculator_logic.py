def calculate_compound(amount, rate_percent, months, cap_months=1, topup=0):
    """
    Расчет сложных процентов с капитализацией.
    """
    rate = rate_percent / 100
    monthly_rate = rate / 12

    current = amount
    total_interest = 0

    graph_months = [0]
    graph_amounts = [round(current, 2)]

    for month in range(1, months + 1):
        if topup > 0:
            current += topup

        interest = current * monthly_rate

        if month % cap_months == 0 or month == months:
            current += interest
            total_interest += interest

        if month % 3 == 0 or month == months:
            graph_months.append(month)
            graph_amounts.append(round(current, 2))

    periods_per_year = 12 / cap_months
    effective_rate = ((1 + rate / periods_per_year) ** periods_per_year - 1) * 100

    return {
        "initial": amount,
        "final_amount": round(current, 2),
        "total_interest": round(total_interest, 2),
        "effective_rate": round(effective_rate, 3),
        "graph_data": (graph_months, graph_amounts),
    }


def calculate_simple(amount, rate_percent, months, topup=0):
    """
    Расчет простых процентов.
    """
    rate = rate_percent / 100
    monthly_rate = rate / 12

    current = amount
    total_interest = 0

    graph_months = [0]
    graph_amounts = [round(current, 2)]

    for month in range(1, months + 1):
        if topup > 0:
            current += topup

        interest = amount * monthly_rate
        current += interest
        total_interest += interest

        if month % 3 == 0 or month == months:
            graph_months.append(month)
            graph_amounts.append(round(current, 2))

    return {
        "final_amount": round(current, 2),
        "total_interest": round(total_interest, 2),
        "graph_data": (graph_months, graph_amounts),
    }


def calculate_tax(interest_amount):
    """
    Учебный расчет налога: 13% с дохода выше 150 000 рублей.
    """
    tax_free_limit = 150000

    if interest_amount <= tax_free_limit:
        return 0

    taxable_amount = interest_amount - tax_free_limit
    return round(taxable_amount * 0.13, 2)


def format_currency(value):
    return f"{value:,.2f}".replace(",", " ")


def get_capitalization_periods():
    return {
        "Ежемесячно": 1,
        "Ежеквартально": 3,
        "Раз в полгода": 6,
        "Ежегодно": 12,
    }
