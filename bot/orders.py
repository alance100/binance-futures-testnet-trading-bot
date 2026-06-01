"""Order execution logic for Binance Futures Testnet."""

from typing import Optional
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

from .logging_config import setup_logger

logger = setup_logger(__name__)


class OrderError(Exception):
    """Raised when an order placement fails."""
    pass


class OrderManager:
    """
    Manages futures order placement on the Binance Testnet.

    Args:
        client: Authenticated python-binance Client instance.
    """

    def __init__(self, client: Client) -> None:
        self.client = client

    # ------------------------------------------------------------------
    # Public order methods
    # ------------------------------------------------------------------

    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
    ) -> dict:
        """
        Place a MARKET order on Binance Futures Testnet.

        Args:
            symbol: Trading pair e.g. BTCUSDT.
            side:   BUY or SELL.
            quantity: Order size.

        Returns:
            Raw API response dict.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
        }
        return self._send_order(params)

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = "GTC",
    ) -> dict:
        """
        Place a LIMIT order on Binance Futures Testnet.

        Args:
            symbol: Trading pair.
            side:   BUY or SELL.
            quantity: Order size.
            price:  Limit price.
            time_in_force: GTC by default.

        Returns:
            Raw API response dict.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "quantity": quantity,
            "price": price,
            "timeInForce": time_in_force,
        }
        return self._send_order(params)

    def place_stop_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        stop_price: float,
    ) -> dict:
        """
        Place a STOP_MARKET order on Binance Futures Testnet.

        Args:
            symbol:     Trading pair.
            side:       BUY or SELL.
            quantity:   Order size.
            stop_price: Trigger price.

        Returns:
            Raw API response dict.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP_MARKET",
            "quantity": quantity,
            "stopPrice": stop_price,
        }
        return self._send_order(params)

    # ------------------------------------------------------------------
    # Internal helper
    # ------------------------------------------------------------------

    def _send_order(self, params: dict) -> dict:
        """
        Send an order to the Binance Futures API.

        Logs the request and response; raises OrderError on failure.

        Args:
            params: Full order parameter dict.

        Returns:
            Raw API response dict.

        Raises:
            OrderError: On Binance API / order exceptions.
        """
        logger.debug("ORDER REQUEST | %s", params)
        try:
            response = self.client.futures_create_order(**params)
            logger.debug("ORDER RESPONSE | %s", response)
            logger.info(
                "Order placed | ID=%s | Symbol=%s | Side=%s | Type=%s | Status=%s",
                response.get("orderId"),
                response.get("symbol"),
                response.get("side"),
                response.get("type"),
                response.get("status"),
            )
            return response
        except BinanceOrderException as exc:
            logger.error("Order exception: %s", exc)
            raise OrderError(f"Order rejected by exchange: {exc}") from exc
        except BinanceAPIException as exc:
            logger.error("API exception: %s", exc)
            raise OrderError(f"Binance API error: {exc}") from exc
        except Exception as exc:
            logger.exception("Unexpected error while placing order.")
            raise OrderError(f"Unexpected error: {exc}") from exc
