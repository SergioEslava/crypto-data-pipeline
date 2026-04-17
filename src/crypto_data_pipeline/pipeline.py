from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict

from .athena import repair_table
from .ingestion import fetch_crypto_prices
from .processing import build_curated_metrics, normalize_price_payload
from .settings import get_settings
from .storage import read_json_from_s3, write_json_to_s3, write_parquet_to_s3


def build_partitioned_paths(run_at: datetime, raw_prefix: str, processed_prefix: str, curated_prefix: str) -> Dict[str, str]:
    run_utc = run_at.astimezone(timezone.utc)
    date_partition = run_utc.strftime("%Y-%m-%d")
    hour_partition = run_utc.strftime("%H")
    return {
        "date": date_partition,
        "hour": hour_partition,
        "raw_key": f"{raw_prefix}/date={date_partition}/hour={hour_partition}/data.json",
        "processed_key": f"{processed_prefix}/date={date_partition}/hour={hour_partition}/data.parquet",
        "curated_key": f"{curated_prefix}/date={date_partition}/data.parquet",
    }


def ingest_crypto_prices(run_at: datetime | None = None, s3_client=None, session=None) -> Dict[str, Any]:
    settings = get_settings()
    execution_time = run_at or datetime.now(timezone.utc)
    paths = build_partitioned_paths(
        execution_time, settings.raw_prefix, settings.processed_prefix, settings.curated_prefix
    )
    payload = fetch_crypto_prices(
        base_url=settings.coingecko_base_url,
        coins=settings.tracked_coins,
        vs_currency=settings.vs_currency,
        session=session,
    )
    write_json_to_s3(settings.s3_bucket, paths["raw_key"], payload, s3_client=s3_client)
    return {
        "bucket": settings.s3_bucket,
        "raw_key": paths["raw_key"],
        "processed_key": paths["processed_key"],
        "curated_key": paths["curated_key"],
        "date": paths["date"],
        "hour": paths["hour"],
    }


def process_raw_dataset(metadata: Dict[str, Any], s3_client=None) -> Dict[str, Any]:
    settings = get_settings()
    raw_payload = read_json_from_s3(metadata["bucket"], metadata["raw_key"], s3_client=s3_client)
    processed_frame = normalize_price_payload(raw_payload, settings.tracked_coins, settings.vs_currency)
    write_parquet_to_s3(metadata["bucket"], metadata["processed_key"], processed_frame, s3_client=s3_client)
    return metadata


def build_curated_dataset(metadata: Dict[str, Any], s3_client=None) -> Dict[str, Any]:
    settings = get_settings()
    raw_payload = read_json_from_s3(metadata["bucket"], metadata["raw_key"], s3_client=s3_client)
    processed_frame = normalize_price_payload(raw_payload, settings.tracked_coins, settings.vs_currency)
    curated_frame = build_curated_metrics(processed_frame)
    write_parquet_to_s3(metadata["bucket"], metadata["curated_key"], curated_frame, s3_client=s3_client)
    return metadata


def refresh_athena_metadata() -> Dict[str, str]:
    settings = get_settings()
    execution_id = repair_table(
        database=settings.athena_database,
        table=settings.athena_table,
        output_location=settings.athena_output_s3,
        workgroup=settings.athena_workgroup,
    )
    return {"query_execution_id": execution_id}
