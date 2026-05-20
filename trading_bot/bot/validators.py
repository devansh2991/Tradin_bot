from __future__ import annotations

from decimal import Decimal, InvalidOperation

VALID_SIDES       = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


class ValidationError(ValueError):
    pass


def validate_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if not s:
        raise ValidationError("symbol can't be empty")
    if not s.isalnum():
        raise ValidationError(f"symbol must be alphanumeric, got '{s}'")
    return s


def validate_side(side: str) -> str:
    s = side.strip().upper()
    if s not in VALID_SIDES:
        raise ValidationError(f"side must be BUY or SELL, got '{side}'")
    return s


def validate_order_type(order_type: str) -> str:
    t = order_type.strip().upper()
    if t not in VALID_ORDER_TYPES:
        raise ValidationError(f"type must be MARKET or LIMIT, got '{order_type}'")
    return t


def validate_quantity(quantity: str) -> Decimal:
    try:
        qty = Decimal(quantity)
    except InvalidOperation:
        raise ValidationError(f"quantity must be a number, got '{quantity}'")
    if qty <= 0:
        raise ValidationError(f"quantity must be positive, got {qty}")
    return qty


def validate_price(price: str | None, order_type: str) -> Decimal | None:
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("--price is required for LIMIT orders")
        try:
            p = Decimal(price)
        except InvalidOperation:
            raise ValidationError(f"price must be a number, got '{price}'")
        if p <= 0:
            raise ValidationError(f"price must be positive, got {p}")
        return p

    if price is not None:
        raise ValidationError("--price should not be set for MARKET orders")
    return None