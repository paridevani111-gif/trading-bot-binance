#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet
Usage examples in README.md
"""
import argparse
import os
import sys

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger
from bot.orders import OrderManager, format_order_response
from bot.validators import ValidationError

logger = setup_logger("cli")


# ------------------------------------------------------------------ #
#  Argument parser
# ------------------------------------------------------------------ #

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--symbol", required=True,
        help="Trading pair symbol (e.g., BTCUSDT)"
    )
    parser.add_argument(
        "--side", required=True, choices=["BUY", "SELL"],
        help="Order side: BUY or SELL"
    )
    parser.add_argument(
        "--type", dest="order_type", required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET"
    )
    parser.add_argument(
        "--quantity", required=True, type=float,
        help="Order quantity (e.g., 0.01)"
    )
    parser.add_argument(
        "--price", type=float, default=None,
        help="Limit price — required for LIMIT orders"
    )
    parser.add_argument(
        "--stop-price", type=float, default=None, dest="stop_price",
        help="Stop price — required for STOP_MARKET orders"
    )
    return parser


# ------------------------------------------------------------------ #
#  Entry point
# ------------------------------------------------------------------ #

def main():
    parser = build_parser()
    args = parser.parse_args()

    # Load credentials from environment
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        logger.error(
            "BINANCE_API_KEY and BINANCE_API_SECRET environment variables must be set."
        )
        sys.exit(1)

    # Print request summary
    print("\n" + "=" * 50)
    print("  ORDER REQUEST SUMMARY")
    print("=" * 50)
    print(f"  Symbol      : {args.symbol.upper()}")
    print(f"  Side        : {args.side}")
    print(f"  Type        : {args.order_type}")
    print(f"  Quantity    : {args.quantity}")
    if args.price:
        print(f"  Price       : {args.price}")
    if args.stop_price:
        print(f"  Stop Price  : {args.stop_price}")
    print("=" * 50)

    try:
        client = BinanceClient(api_key, api_secret)
        manager = OrderManager(client)

        response = manager.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )

        print(format_order_response(response))
        print("\n  ✓ Order placed successfully!\n")
        logger.info("Order completed successfully. orderId=%s", response.get("orderId"))

    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\n  ✗ Validation Error: {exc}\n")
        sys.exit(2)

    except BinanceClientError as exc:
        logger.error("API error: %s", exc)
        print(f"\n  ✗ API Error: {exc}\n")
        sys.exit(3)

    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
        print(f"\n  ✗ Unexpected Error: {exc}\n")
        sys.exit(4)


if __name__ == "__main__":
    main()
