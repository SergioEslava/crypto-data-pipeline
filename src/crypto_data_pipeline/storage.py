from __future__ import annotations

import io
import json
from typing import Any

import boto3
import pandas as pd


def get_s3_client():
    return boto3.client("s3")


def write_json_to_s3(bucket: str, key: str, payload: Any, s3_client=None) -> None:
    client = s3_client or get_s3_client()
    client.put_object(
        Bucket=bucket,
        Key=key,
        Body=json.dumps(payload, ensure_ascii=True, indent=2).encode("utf-8"),
        ContentType="application/json",
    )


def read_json_from_s3(bucket: str, key: str, s3_client=None) -> Any:
    client = s3_client or get_s3_client()
    response = client.get_object(Bucket=bucket, Key=key)
    return json.loads(response["Body"].read().decode("utf-8"))


def write_parquet_to_s3(bucket: str, key: str, frame: pd.DataFrame, s3_client=None) -> None:
    client = s3_client or get_s3_client()
    buffer = io.BytesIO()
    frame.to_parquet(buffer, index=False)
    buffer.seek(0)
    client.put_object(
        Bucket=bucket,
        Key=key,
        Body=buffer.getvalue(),
        ContentType="application/octet-stream",
    )

