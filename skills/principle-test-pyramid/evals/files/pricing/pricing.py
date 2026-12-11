RATES = {"basic": 0, "silver": 10}


def discount(total, tier):
    return total - total * RATES[tier] // 100
