import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logger("client")


class BinanceClientError(Exception):
    pass


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    # ------------------------------------------------------------------ #
    #  Internal helpers
    # ------------------------------------------------------------------ #

    def _sign(self, params: Dict[str, Any]) -> str:
        query = urlencode(params)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _get(self, path: str, params: Optional[Dict] = None, signed: bool = False) -> Dict:
        params = params or {}
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._sign(params)

        url = f"{BASE_URL}{path}"
        logger.debug("GET %s | params=%s", url, {k: v for k, v in params.items() if k != "signature"})

        try:
            resp = self.session.get(url, params=params, timeout=10)
            self._raise_for_status(resp)
            data = resp.json()
            logger.debug("GET response: %s", data)
            return data
        except requests.exceptions.RequestException as exc:
            logger.error("Network error on GET %s: %s", url, exc)
            raise BinanceClientError(f"Network error: {exc}") from exc

    def _post(self, path: str, params: Dict[str, Any]) -> Dict:
        params["timestamp"] = int(time.time() * 1000)
        params["signature"] = self._sign(params)

        url = f"{BASE_URL}{path}"
        logger.debug("POST %s | params=%s", url, {k: v for k, v in params.items() if k != "signature"})

        try:
            resp = self.session.post(url, data=params, timeout=10)
            self._raise_for_status(resp)
            data = resp.json()
            logger.debug("POST response: %s", data)
            return data
        except requests.exceptions.RequestException as exc:
            logger.error("Network error on POST %s: %s", url, exc)
            raise BinanceClientError(f"Network error: {exc}") from exc

    @staticmethod
    def _raise_for_status(resp: requests.Response) -> None:
        if not resp.ok:
            try:
                err = resp.json()
                msg = f"Binance API error {err.get('code')}: {err.get('msg')}"
            except Exception:
                msg = f"HTTP {resp.status_code}: {resp.text}"
            logger.error(msg)
            raise BinanceClientError(msg)

    # ------------------------------------------------------------------ #
    #  Public API methods
    # ------------------------------------------------------------------ #

    def get_server_time(self) -> int:
        data = self._get("/fapi/v1/time")
        return data["serverTime"]

    def get_exchange_info(self) -> Dict:
        return self._get("/fapi/v1/exchangeInfo")

    def place_order(self, **kwargs) -> Dict:
        return self._post("/fapi/v1/order", kwargs)
