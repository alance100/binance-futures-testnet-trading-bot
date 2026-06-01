#!/usr/bin/env python3
"""Quick connectivity test for the Binance Futures Testnet."""

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger

logger = setup_logger("test_connection")


def main() -> None:
    print("Testing Binance Futures Testnet connection…")
    try:
        bc = BinanceClient()
        bc.test_connection()

        client = bc.get_client()

        # Fetch account info to verify credentials
        account = client.futures_account()
        balance_usdt = next(
            (b for b in account.get("assets", []) if b["asset"] == "USDT"), None
        )

        print("\n✓ Connection successful!")
        print(f"  Testnet USDT Balance : {balance_usdt['availableBalance'] if balance_usdt else 'N/A'}")
        print(f"  Total Wallet Balance : {account.get('totalWalletBalance', 'N/A')} USDT")

    except BinanceClientError as exc:
        print(f"\n✗ Connection failed: {exc}")


if __name__ == "__main__":
    main()
