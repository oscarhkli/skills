from pricing import discount


def checkout(cart, tier):
    total = sum(price * qty for price, qty in cart)
    return {"total": discount(total, tier)}
