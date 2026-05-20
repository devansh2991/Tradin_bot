from __future__ import annotations

from decimal import Decimal
from typing import Any

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException, BinanceRequestException

from .logging_config import setup_logger

logger = setup_logger(__name__)


class OrderError(RuntimeError):
    """Wraps exchange errors so callers don't need to import binance exceptions directly."""


def _build_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: Decimal,
    price: Decimal | None,
) -> dict[str, Any]:
    params: dict[str, Any] = {
        "symbol":   symbol,
        "side":     side,
        "type":     order_type,
        "quantity": str(quantity),
    }
    if order_type == "LIMIT":
        params["price"]       = str(price)
        params["timeInForce"] = "GTC"
    return params


def place_order(
    client: Client,
    symbol: str,
    side: str,
    order_type: str,
    quantity: Decimal,
    price: Decimal | None = None,
) -> dict[str, Any]:
    params = _build_params(symbol, side, order_type, quantity, price)
    logger.info("placing order — %s", params)

    try:
        response: dict[str, Any] = client.futures_create_order(**params)
    except BinanceOrderException as exc:
        logger.error("order rejected: %s | params: %s", exc, params)
        raise OrderError(f"order rejected: {exc.message} (code {exc.code})") from exc
    except BinanceAPIException as exc:
        logger.error("API error: %s | params: %s", exc, params)
        raise OrderError(f"API error: {exc.message} (code {exc.code})") from exc
    except BinanceRequestException as exc:
        logger.error("network/request error: %s | params: %s", exc, params)
        raise OrderError(f"network/request error: {exc}") from exc
    except Exception as exc:
        logger.exception("unexpected error: %s", exc)
        raise OrderError(f"unexpected error: {exc}") from exc

    logger.info("order placed — %s", response)
    return response


def extract_summary(response: dict[str, Any]) -> dict[str, Any]:
    keys = ("orderId", "symbol", "side", "type", "status",
            "executedQty", "avgPrice", "price", "origQty", "timeInForce")
    return {k: response.get(k) for k in keys}


def extract_response_details(response: dict[str, Any]) -> dict[str, Any]:
    keys = ("orderId", "status", "executedQty", "avgPrice")
    return {k: response.get(k) for k in keys}