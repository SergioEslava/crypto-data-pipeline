from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Tuple


@dataclass(frozen=True)
class PipelineSettings:
    aws_region: str = field(default_factory=lambda: os.getenv("AWS_REGION", "eu-west-1"))
    s3_bucket: str = field(default_factory=lambda: os.getenv("S3_BUCKET", "crypto-data"))
    coingecko_base_url: str = field(
        default_factory=lambda: os.getenv("COINGECKO_BASE_URL", "https://api.coingecko.com/api/v3")
    )
    tracked_coins: Tuple[str, ...] = field(
        default_factory=lambda: tuple(
            coin.strip()
            for coin in os.getenv("TRACKED_COINS", "bitcoin,ethereum,solana").split(",")
            if coin.strip()
        )
    )
    vs_currency: str = field(default_factory=lambda: os.getenv("VS_CURRENCY", "usd"))
    athena_database: str = field(default_factory=lambda: os.getenv("ATHENA_DATABASE", "crypto_analytics"))
    athena_workgroup: str = field(default_factory=lambda: os.getenv("ATHENA_WORKGROUP", "primary"))
    athena_output_s3: str = field(
        default_factory=lambda: os.getenv("ATHENA_OUTPUT_S3", "s3://crypto-data/athena-results/")
    )
    raw_prefix: str = field(default_factory=lambda: os.getenv("RAW_PREFIX", "raw/crypto_prices"))
    processed_prefix: str = field(
        default_factory=lambda: os.getenv("PROCESSED_PREFIX", "processed/crypto_prices")
    )
    curated_prefix: str = field(default_factory=lambda: os.getenv("CURATED_PREFIX", "curated/crypto_prices"))
    athena_table: str = field(default_factory=lambda: os.getenv("ATHENA_TABLE", "crypto_prices_curated"))


def get_settings() -> PipelineSettings:
    return PipelineSettings()
