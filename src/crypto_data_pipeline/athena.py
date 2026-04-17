from __future__ import annotations

import time

import boto3


def get_athena_client():
    return boto3.client("athena")


def repair_table(database: str, table: str, output_location: str, workgroup: str, athena_client=None) -> str:
    client = athena_client or get_athena_client()
    response = client.start_query_execution(
        QueryString=f"MSCK REPAIR TABLE {database}.{table}",
        QueryExecutionContext={"Database": database},
        ResultConfiguration={"OutputLocation": output_location},
        WorkGroup=workgroup,
    )
    execution_id = response["QueryExecutionId"]

    while True:
        status_response = client.get_query_execution(QueryExecutionId=execution_id)
        state = status_response["QueryExecution"]["Status"]["State"]
        if state in {"SUCCEEDED", "FAILED", "CANCELLED"}:
            if state != "SUCCEEDED":
                reason = status_response["QueryExecution"]["Status"].get("StateChangeReason", "unknown error")
                raise RuntimeError(f"Athena repair failed: {reason}")
            return execution_id
        time.sleep(2)
