"""Input validation for order parameters."""

from typing import Optional


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


class ValidationError(ValueError):
    """Raised when order parameter validation fails."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate trading symbol.

    Args:
        symbol: Trading pair e.g. BTCUSDT.

    Returns:
        Uppercased symbol string.

    Raises:
        ValidationError: If symbol is empty or not a string.
    """
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValidationError("Symbol must be a non-empty string (e.g. BTCUSDT).")
    return symbol.strip().upper()


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: BUY or SELL.

    Returns:
        Uppercased side string.

    Raises:
        ValidationError: If side is not BUY or SELL.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Side must be one of {VALID_SIDES}. Got: '{side}'.")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: MARKET, LIMIT, or STOP_MARKET.

    Returns:
        Uppercased order type string.

    Raises:
        ValidationError: If order type is not supported.
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Order type must be one of {VALID_ORDER_TYPES}. Got: '{order_type}'."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """
    Validate order quantity.

    Args:
        quantity: Quantity to trade.

    Returns:
        Validated quantity as float.

    Raises:
        ValidationError: If quantity is not positive.
    """
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError("Quantity must be a numeric value.")
    if quantity <= 0:
        raise ValidationError(f"Quantity must be greater than 0. Got: {quantity}.")
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate price field based on order type.

    LIMIT and STOP_MARKET require a positive price.
    MARKET orders ignore price.

    Args:
        price: Price value (can be None for MARKET).
        order_type: The validated order type string.

    Returns:
        Validated price float, or None for MARKET orders.

    Raises:
        ValidationError: If price is missing/invalid for LIMIT or STOP_MARKET.
    """
    if order_type == "MARKET":
        return None  # price is irrelevant for market orders

    if price is None:
        raise ValidationError(
            f"Price is required for {order_type} orders."
        )
    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValidationError("Price must be a numeric value.")
    if price <= 0:
        raise ValidationError(f"Price must be greater than 0. Got: {price}.")
    return price


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """
    Run all validations and return a clean params dict.

    Args:
        symbol: Trading pair.
        side: BUY or SELL.
        order_type: MARKET, LIMIT, or STOP_MARKET.
        quantity: Trade quantity.
        price: Optional price (required for LIMIT / STOP_MARKET).

    Returns:
        Dict with validated and normalised fields.
    """
    validated_type = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, validated_type),
    }
