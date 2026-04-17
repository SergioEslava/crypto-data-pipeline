from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Iterable

import pandas as pd


def normalize_price_payload(payload: Dict[str, Any], tracked_coins: Iterable[str], vs_currency: str) -> pd.DataFrame:
    rows = []
    extracted_at = pd.to_datetime(payload["extracted_at"], utc=True)

    for coin in tracked_coins:
        coin_payload = payload.get("data", {}).get(coin)
        if not coin_payload:
            continue

        last_updated_at = coin_payload.get("last_updated_at")
        timestamp = int(last_updated_at) if last_updated_at else int(extracted_at.timestamp())
        event_datetime = datetime.fromtimestamp(timestamp, tz=timezone.utc)
        price = coin_payload.get(vs_currency)
        if price is None:
            continue

        rows.append(
            {
                "timestamp": timestamp,
                "datetime": event_datetime.isoformat(),
                "coin": coin,
                "price_usd": float(price),
                "ingested_at": extracted_at.isoformat(),
            }
        )

    frame = pd.DataFrame(rows)
    if frame.empty:
        return pd.DataFrame(columns=["timestamp", "datetime", "coin", "price_usd", "ingested_at"])

    frame["timestamp"] = frame["timestamp"].astype("int64")
    frame["datetime"] = pd.to_datetime(frame["datetime"], utc=True).dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    frame["coin"] = frame["coin"].astype("string")
    frame["price_usd"] = frame["price_usd"].astype("float64")
    frame["ingested_at"] = pd.to_datetime(frame["ingested_at"], utc=True).dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    return frame.dropna(subset=["coin", "price_usd"]).sort_values(["coin", "timestamp"]).reset_index(drop=True)


def build_curated_metrics(processed_frame: pd.DataFrame) -> pd.DataFrame:
    if processed_frame.empty:
        return pd.DataFrame(
            columns=[
                "date",
                "coin",
                "avg_price_usd",
                "min_price_usd",
                "max_price_usd",
                "observations",
                "sma_3",
            ]
        )

    frame = processed_frame.copy()
    frame["datetime"] = pd.to_datetime(frame["datetime"], utc=True)
    frame["date"] = frame["datetime"].dt.strftime("%Y-%m-%d")

    aggregated = (
        frame.groupby(["date", "coin"], as_index=False)
        .agg(
            avg_price_usd=("price_usd", "mean"),
            min_price_usd=("price_usd", "min"),
            max_price_usd=("price_usd", "max"),
            observations=("price_usd", "count"),
        )
        .sort_values(["coin", "date"])
        .reset_index(drop=True)
    )
    aggregated["sma_3"] = (
        aggregated.groupby("coin")["avg_price_usd"]
        .transform(lambda series: series.rolling(window=3, min_periods=1).mean())
        .astype("float64")
    )
    return aggregated
