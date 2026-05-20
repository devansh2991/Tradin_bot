from __future__ import annotations

import os

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from .logging_config import setup_logger

logger = setup_logger(__name__)

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


def create_client() -> Client:
    """Connect to the Binance Futures testnet and return an authenticated client."""
    api_key    = os.environ.get("BINANCE_API_KEY", "")
    api_secret = os.environ.get("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        raise EnvironmentError(
            "BINANCE_API_KEY and BINANCE_API_SECRET must be set (check your .env)."
        )

    use_testnet = os.environ.get("USE_TESTNET", "true").lower() == "true"
    client = Client(api_key=api_key, api_secret=api_secret, testnet=use_testnet)

    if use_testnet:
        # python-binance defaults to the spot testnet; swap in the futures endpoint
        client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"
    else:
        # Mainnet futures URL
        client.FUTURES_URL = "https://fapi.binance.com/fapi"

    try:
        server_time = client.futures_time()
        logger.debug("testnet ping OK — server time: %s", server_time)
    except (BinanceAPIException, BinanceRequestException) as exc:
        logger.error("couldn't reach Binance Futures testnet: %s", exc)
        raise
    except Exception as exc:
        logger.exception("unexpected error while connecting to Binance Futures")
        raise

    return client