"""
Converts a natural-language business question into a BigQuery Standard SQL
query, grounded in the clickstream table schema, using Gemini on Vertex AI.
"""
import re

import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig

from config import PROJECT_ID, REGION, GEMINI_MODEL, TABLE_SCHEMA_DESCRIPTION, FULL_TABLE_ID

vertexai.init(project=PROJECT_ID, location=REGION)

SYSTEM_INSTRUCTION = f"""
You are a precise SQL generator for Google BigQuery (Standard SQL dialect).

You ONLY have access to this table:
{TABLE_SCHEMA_DESCRIPTION}

Rules:
- Generate exactly ONE SELECT statement that answers the user's question.
- NEVER generate INSERT, UPDATE, DELETE, DROP, CREATE, MERGE, or DDL/DML of any kind.
- Always fully qualify the table as `{FULL_TABLE_ID}`.
- Use DATE(event_time) or TIMESTAMP_SUB/CURRENT_TIMESTAMP() for relative time windows
  (e.g. "last hour", "today", "this week").
- If the question is ambiguous, make the most reasonable assumption rather than asking
  for clarification.
- Prefer clear column aliases in the SELECT list.
- Return ONLY the raw SQL query. No markdown fences, no explanation, no commentary.
"""


class NL2SQLError(Exception):
    pass


def _extract_sql(text: str) -> str:
    """Strip markdown fences if the model adds them despite instructions."""
    text = text.strip()
    fence_match = re.search(r"```(?:sql)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if fence_match:
        text = fence_match.group(1).strip()
    return text


def generate_sql(question: str) -> str:
    model = GenerativeModel(GEMINI_MODEL, system_instruction=SYSTEM_INSTRUCTION)
    response = model.generate_content(
        f"Business question: {question}\n\nSQL query:",
        generation_config=GenerationConfig(temperature=0.1, max_output_tokens=512),
    )

    if not response.candidates:
        raise NL2SQLError("Gemini returned no candidates for this question.")

    sql = _extract_sql(response.text)

    if not sql:
        raise NL2SQLError("Gemini returned an empty SQL query.")

    return sql
