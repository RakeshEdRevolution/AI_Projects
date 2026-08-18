"""
Converts raw BigQuery result rows into a clear natural-language answer,
so non-technical stakeholders never have to read a table or write SQL.
"""
import json

import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig

from config import PROJECT_ID, REGION, GEMINI_MODEL

vertexai.init(project=PROJECT_ID, location=REGION)

SYSTEM_INSTRUCTION = """
You explain BigQuery query results to non-technical business stakeholders.
Given the original question and the resulting rows (as JSON), write a short,
clear, plain-English answer.

Rules:
- Lead with the direct answer to the question.
- Cite the concrete numbers from the data.
- If there are multiple rows, summarize the pattern rather than listing every row.
- Keep it to 2-4 sentences. No SQL, no code, no markdown tables.
- If the result set is empty, say so plainly and suggest a likely reason
  (e.g. no matching events in that time window).
"""

MAX_ROWS_IN_PROMPT = 50


def summarize(question: str, rows: list) -> str:
    model = GenerativeModel(GEMINI_MODEL, system_instruction=SYSTEM_INSTRUCTION)

    sample = rows[:MAX_ROWS_IN_PROMPT]
    prompt = (
        f"Question: {question}\n\n"
        f"Result rows ({len(rows)} total, showing up to {MAX_ROWS_IN_PROMPT}):\n"
        f"{json.dumps(sample, default=str)}\n\n"
        f"Plain-English answer:"
    )

    response = model.generate_content(
        prompt,
        generation_config=GenerationConfig(temperature=0.3, max_output_tokens=300),
    )
    return response.text.strip()
