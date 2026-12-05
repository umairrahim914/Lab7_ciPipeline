# app/inventory.py
def add_stock(stock, item, qty):
    """Add qty to item in stock dictionary and return it."""
    if qty < 0:
        raise ValueError("qty cannot be negative")
    stock[item] = stock.get(item, 0) + qty
    return stock


def remove_stock(stock, item, qty):
    """Remove qty from item in stock; raise ValueError if qty exceeds stock."""
    if qty < 0:
        raise ValueError("qty cannot be negative")
    available = stock.get(item, 0)
    if qty > available:
        raise ValueError(f"Not enough stock for {item}: need {qty}, have {available}")
    stock[item] = available - qty
    return stock


def low_stock(stock, threshold):
    """Return items whose stock quantity is less than or equal to threshold."""
    return [item for item, qty in stock.items() if qty <= threshold]
