"""
Executes generated SQL against BigQuery with guardrails:
- only SELECT is allowed
- dry_run first to validate + estimate bytes scanned
- auto-appends a LIMIT if the query doesn't have one
- caps bytes billed to protect against runaway cost
"""
import re

from google.cloud import bigquery

from config import PROJECT_ID

client = bigquery.Client(project=PROJECT_ID)

MAX_BYTES_BILLED = 500 * 1024 * 1024  # 500 MB safety cap per query
DEFAULT_ROW_LIMIT = 500

_FORBIDDEN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|MERGE|TRUNCATE|GRANT|CALL)\b",
    re.IGNORECASE,
)


class QueryRejectedError(Exception):
    pass


def _validate(sql: str) -> None:
    stripped = sql.strip().rstrip(";")
    if not stripped.upper().startswith("SELECT") and not stripped.upper().startswith("WITH"):
        raise QueryRejectedError("Only SELECT queries are allowed.")
    if _FORBIDDEN.search(stripped):
        raise QueryRejectedError("Query contains a disallowed keyword.")


def _ensure_limit(sql: str) -> str:
    stripped = sql.strip().rstrip(";")
    if re.search(r"\bLIMIT\s+\d+\b", stripped, re.IGNORECASE):
        return stripped
    return f"{stripped}\nLIMIT {DEFAULT_ROW_LIMIT}"


def dry_run(sql: str) -> int:
    """Returns estimated bytes that would be scanned, without running the query."""
    job_config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
    job = client.query(sql, job_config=job_config)
    return job.total_bytes_processed


def run_query(sql: str):
    """Validates, dry-runs, then executes the query. Returns a list of dict rows."""
    _validate(sql)
    sql = _ensure_limit(sql)

    estimated_bytes = dry_run(sql)  # raises if invalid SQL
    job_config = bigquery.QueryJobConfig(maximum_bytes_billed=MAX_BYTES_BILLED)
    job = client.query(sql, job_config=job_config)
    rows = [dict(row) for row in job.result()]

    return rows, estimated_bytes
