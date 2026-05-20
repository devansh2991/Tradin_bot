from __future__ import annotations

import argparse
import sys
from typing import Any

from bot.logging_config import setup_logger
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = setup_logger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place orders on the Binance Futures testnet.",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument("--symbol",   required=True, help="trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",     required=True, help="BUY or SELL")
    parser.add_argument("--type",     dest="order_type", required=True, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="order size")
    parser.add_argument("--price",    default=None,  help="limit price (LIMIT orders only)")
    return parser


def print_summary(summary: dict) -> None:
    print("\n" + "=" * 48)
    print("  ORDER REQUEST SUMMARY")
    print("=" * 48)
    for key, value in summary.items():
        if value is not None:
            print(f"  {key:<14}: {value}")
    print("=" * 48 + "\n")


def print_response_details(details: dict[str, Any]) -> None:
    print("\n" + "=" * 48)
    print("  ORDER RESPONSE DETAILS")
    print("=" * 48)
    for key, value in details.items():
        if value is not None:
            print(f"  {key:<14}: {value}")
    print("=" * 48 + "\n")


def main() -> None:
    args = build_parser().parse_args()

    try:
        from bot.client import create_client
        from bot.orders import OrderError, extract_response_details, extract_summary, place_order
    except ImportError as exc:
        print("[FAILED] missing runtime dependency.", file=sys.stderr)
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.quantity)
        price      = validate_price(args.price, order_type)
    except ValidationError as exc:
        logger.error("bad input: %s", exc)
        print("[FAILED] order request validation failed.", file=sys.stderr)
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    logger.info("args ok — %s %s %s qty=%s price=%s", side, order_type, symbol, quantity, price)

    try:
        client = create_client()
    except EnvironmentError as exc:
        print("[FAILED] could not initialize Binance client.", file=sys.stderr)
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print("[FAILED] could not initialize Binance client.", file=sys.stderr)
        print(f"[ERROR] couldn't connect to Binance: {exc}", file=sys.stderr)
        sys.exit(1)

    request_summary = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
        "price": price,
    }

    logger.info("request summary — %s", request_summary)
    print_summary(request_summary)
    print(f"Placing {order_type} {side} order for {quantity} {symbol}…")

    try:
        response = place_order(client, symbol, side, order_type, quantity, price)
    except OrderError as exc:
        print("[FAILED] order placement failed.", file=sys.stderr)
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    print_response_details(extract_response_details(response))
    print("[SUCCESS] order placed successfully.")
    print_summary(extract_summary(response))


if __name__ == "__main__":
    main()