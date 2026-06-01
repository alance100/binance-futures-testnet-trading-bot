"""Binance Futures Testnet client setup."""

import os
from binance.client import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv

from .logging_config import setup_logger

logger = setup_logger(__name__)

# Binance Futures Testnet base URLs
FUTURES_TESTNET_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised when the Binance client cannot be initialised."""
    pass


class BinanceClient:
    """
    Authenticated Binance Futures Testnet client.

    Loads API_KEY and API_SECRET from the .env file and configures
    the python-binance Client to point at the testnet endpoints.
    """

    def __init__(self) -> None:
        """Initialise client by loading credentials and connecting."""
        load_dotenv()

        api_key = os.getenv("API_KEY")
        api_secret = os.getenv("API_SECRET")

        if not api_key:
            raise BinanceClientError(
                "API_KEY is missing. Add it to your .env file."
            )
        if not api_secret:
            raise BinanceClientError(
                "API_SECRET is missing. Add it to your .env file."
            )

        logger.debug("Initialising Binance Futures Testnet client…")

        self.client = Client(
            api_key=api_key,
            api_secret=api_secret,
            testnet=True,  # Routes REST + WebSocket to testnet automatically
        )

        # Override futures base URL explicitly for safety
        self.client.FUTURES_URL = FUTURES_TESTNET_URL + "/fapi"

        logger.info("Binance Futures Testnet client ready.")

    def get_client(self) -> Client:
        """Return the authenticated python-binance Client instance."""
        return self.client

    def test_connection(self) -> bool:
        """
        Ping the testnet to verify connectivity.

        Returns:
            True if ping succeeds.

        Raises:
            BinanceClientError: On network or API failure.
        """
        try:
            self.client.futures_ping()
            logger.info("Testnet ping successful.")
            return True
        except BinanceAPIException as exc:
            raise BinanceClientError(f"Testnet ping failed: {exc}") from exc
