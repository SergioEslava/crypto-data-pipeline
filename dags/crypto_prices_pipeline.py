from __future__ import annotations

from datetime import datetime, timedelta

from airflow.decorators import dag, task

from src.crypto_data_pipeline.pipeline import (
    build_curated_dataset,
    ingest_crypto_prices,
    process_raw_dataset,
    refresh_athena_metadata,
)


@dag(
    dag_id="crypto_prices_pipeline",
    schedule="0 * * * *",
    start_date=datetime(2026, 4, 17),
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
    tags=["crypto", "aws", "athena", "superset"],
)
def crypto_prices_pipeline():
    @task(task_id="ingest_data")
    def ingest_task():
        return ingest_crypto_prices()

    @task(task_id="process_data")
    def process_task(metadata: dict):
        return process_raw_dataset(metadata)

    @task(task_id="build_curated")
    def curated_task(metadata: dict):
        return build_curated_dataset(metadata)

    @task(task_id="refresh_athena_metadata")
    def repair_task():
        return refresh_athena_metadata()

    ingestion_metadata = ingest_task()
    processed_metadata = process_task(ingestion_metadata)
    curated_task(processed_metadata) >> repair_task()


dag = crypto_prices_pipeline()
