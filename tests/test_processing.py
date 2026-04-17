from __future__ import annotations

import pandas as pd

from src.crypto_data_pipeline.processing import build_curated_metrics, normalize_price_payload


def test_normalize_price_payload_keeps_expected_schema():
    payload = {
        "extracted_at": "2026-04-17T20:00:00+00:00",
        "vs_currency": "usd",
        "data": {
            "bitcoin": {"usd": 84500.25, "last_updated_at": 1776456000},
            "ethereum": {"usd": 1620.1, "last_updated_at": 1776456000},
        },
    }

    frame = normalize_price_payload(payload, ["bitcoin", "ethereum"], "usd")

    assert list(frame.columns) == ["timestamp", "datetime", "coin", "price_usd", "ingested_at"]
    assert frame.shape == (2, 5)
    assert frame["coin"].tolist() == ["bitcoin", "ethereum"]
    assert frame["price_usd"].tolist() == [84500.25, 1620.1]


def test_build_curated_metrics_computes_daily_stats_and_sma():
    frame = pd.DataFrame(
        [
            {"datetime": "2026-04-15T10:00:00Z", "coin": "bitcoin", "price_usd": 80000.0},
            {"datetime": "2026-04-15T11:00:00Z", "coin": "bitcoin", "price_usd": 82000.0},
            {"datetime": "2026-04-16T10:00:00Z", "coin": "bitcoin", "price_usd": 84000.0},
            {"datetime": "2026-04-17T10:00:00Z", "coin": "bitcoin", "price_usd": 86000.0},
        ]
    )

    curated = build_curated_metrics(frame)

    assert curated["date"].tolist() == ["2026-04-15", "2026-04-16", "2026-04-17"]
    assert curated["avg_price_usd"].round(2).tolist() == [81000.0, 84000.0, 86000.0]
    assert curated["min_price_usd"].tolist() == [80000.0, 84000.0, 86000.0]
    assert curated["max_price_usd"].tolist() == [82000.0, 84000.0, 86000.0]
    assert curated["observations"].tolist() == [2, 1, 1]
    assert curated["sma_3"].round(2).tolist() == [81000.0, 82500.0, 83666.67]
