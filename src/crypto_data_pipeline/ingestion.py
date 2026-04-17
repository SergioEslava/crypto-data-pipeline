from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Iterable

import requests


def fetch_crypto_prices(
    base_url: str,
    coins: Iterable[str],
    vs_currency: str,
    session: requests.Session | None = None,
) -> Dict[str, Any]:
    client = session or requests.Session()
    response = client.get(
        f"{base_url}/simple/price",
        params={
            "ids": ",".join(coins),
            "vs_currencies": vs_currency,
            "include_last_updated_at": "true",
        },
        timeout=30,
    )
    response.raise_for_status()
    api_payload = response.json()
    extracted_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    return {
        "extracted_at": extracted_at,
        "vs_currency": vs_currency,
        "data": api_payload,
    }
