from __future__ import annotations
from google.cloud import bigquery
import pandas as pd

def load_to_bigquery(
    tables: dict[str, pd.DataFrame],
    project_id: str,
    dataset_id: str,
) -> None:
    """
    Load: Upload transformed tables to BigQuery (replace tables).
    Uses Application Default Credentials (gcloud auth application-default login).
    """
    client = bigquery.Client(project=project_id)
    dataset_ref = f"{project_id}.{dataset_id}"

    for table_name, df in tables.items():
        table_id = f"{dataset_ref}.{table_name}"

        job_config = bigquery.LoadJobConfig(
            write_disposition="WRITE_TRUNCATE"  # replace table content
        )

        load_job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
        load_job.result()  # wait

        print(f"Loaded {table_name}: {df.shape[0]} rows -> {table_id}")