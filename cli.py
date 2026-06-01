#!/usr/bin/env python3
"""
Command-line interface for the Binance Futures Testnet Trading Bot.

Usage examples:
    python cli.py --symbol BTCUSDT --side BUY  --type MARKET     --quantity 0.001
    python cli.py --symbol BTCUSDT --side BUY  --type LIMIT      --quantity 0.001 --price 90000
    python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --price 95000
"""

import argparse
import sys
from typing import Optional

from bot.client import BinanceClient, BinanceClientError
from bot.orders import OrderManager, OrderError
from bot.validators import validate_all, ValidationError
from bot.logging_config import setup_logger

logger = setup_logger("cli")

# ── Formatting helpers ────────────────────────────────────────────────


def print_request(symbol: str, side: str, order_type: str, quantity: float, price: Optional[float]) -> None:
    print("\n" + "=" * 36)
    print("ORDER REQUEST")
    print("=" * 36)
    print(f"  Symbol   : {symbol}")
    print(f"  Side     : {side}")
    print(f"  Type     : {order_type}")
    print(f"  Quantity : {quantity}")
    print(f"  Price    : {price if price is not None else 'N/A (Market)'}")
    print("=" * 36 + "\n")


def print_response(response: dict) -> None:
    print("\n" + "=" * 36)
    print("ORDER RESPONSE")
    print("=" * 36)
    print(f"  Order ID     : {response.get('orderId', 'N/A')}")
    print(f"  Status       : {response.get('status', 'N/A')}")
    print(f"  Executed Qty : {response.get('executedQty', '0')}")
    print(f"  Avg Price    : {response.get('avgPrice', '0')}")
    print("=" * 36)
    print("\n✓ Order Placed Successfully\n")


def print_failure(reason: str) -> None:
    print("\n✗ Order Failed")
    print(f"  Reason: {reason}\n")


# ── Argument parsing ──────────────────────────────────────────────────


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--symbol",   required=True,  help="Trading pair e.g. BTCUSDT")
    parser.add_argument("--side",     required=True,  help="BUY or SELL")
    parser.add_argument("--type",     required=True,  dest="order_type", help="MARKET | LIMIT | STOP_MARKET")
    parser.add_argument("--quantity", required=True,  type=float, help="Order quantity")
    parser.add_argument("--price",    required=False, type=float, default=None,
                        help="Price (required for LIMIT and STOP_MARKET)")
    return parser


# ── Main ──────────────────────────────────────────────────────────────


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # 1. Validate inputs
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        print_failure(str(exc))
        logger.warning("Validation error: %s", exc)
        sys.exit(1)

    # 2. Print order summary
    print_request(
        symbol=params["symbol"],
        side=params["side"],
        order_type=params["order_type"],
        quantity=params["quantity"],
        price=params["price"],
    )

    # 3. Initialise client
    try:
        binance = BinanceClient()
        manager = OrderManager(binance.get_client())
    except BinanceClientError as exc:
        print_failure(str(exc))
        logger.error("Client initialisation failed: %s", exc)
        sys.exit(1)

    # 4. Place order
    try:
        order_type = params["order_type"]

        if order_type == "MARKET":
            response = manager.place_market_order(
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
            )
        elif order_type == "LIMIT":
            response = manager.place_limit_order(
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
                price=params["price"],
            )
        elif order_type == "STOP_MARKET":
            response = manager.place_stop_market_order(
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
                stop_price=params["price"],
            )
        else:
            # Should never reach here after validation, but just in case
            print_failure(f"Unsupported order type: {order_type}")
            sys.exit(1)

        print_response(response)

    except OrderError as exc:
        print_failure(str(exc))
        logger.error("Order failed: %s", exc)
        sys.exit(1)
    except Exception as exc:
        print_failure(f"Unexpected error: {exc}")
        logger.exception("Unexpected error in main.")
        sys.exit(1)


if __name__ == "__main__":
    main()
