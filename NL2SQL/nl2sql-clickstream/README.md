# NL2SQL Clickstream Analytics (GCP + Gemini)

Ask business questions in plain English about live clickstream data and get
back a natural-language answer — no SQL required.

```
[Simulator] --publish--> [Pub/Sub topic] --push--> [Cloud Function] --stream insert--> [BigQuery]
                                                                                            ^
                                                                                            |
[User] --NL question--> [Streamlit on Cloud Run] --Gemini: NL->SQL--> executes on BigQuery -/
                              ^                                            |
                              |-------------- Gemini: rows -> NL summary --/
```

## Components

| Piece | GCP Service | File |
|---|---|---|
| Event ingestion | Pub/Sub | `functions/ingest_to_bq` |
| Storage / query engine | BigQuery | `sql/create_dataset.sql` |
| Event generator (stand-in for real clickstream) | Cloud Run Job / local script | `simulator/generate_events.py` |
| NL → SQL | Vertex AI Gemini | `app/nl2sql.py` |
| SQL execution + guardrails | BigQuery client | `app/bq_executor.py` |
| Rows → NL summary | Vertex AI Gemini | `app/summarizer.py` |
| UI | Streamlit on Cloud Run | `app/app.py` |

## One-time setup

```bash
export PROJECT_ID=your-project-id
export REGION=us-central1

# 1. Enable required APIs
bash setup/01_enable_apis.sh

# 2. Create BigQuery dataset/table + Pub/Sub topic + service account
bash setup/02_create_resources.sh

# 3. Deploy the ingestion Cloud Function (Pub/Sub -> BigQuery)
bash setup/03_deploy_function.sh

# 4. Deploy the Streamlit app to Cloud Run
bash setup/04_deploy_cloud_run.sh
```

## Run the simulator (generates fake clickstream events)

```bash
cd simulator
pip install -r requirements.txt
python generate_events.py --project $PROJECT_ID --rate 5   # 5 events/sec
```

Watch events land in BigQuery:
```bash
bq query --use_legacy_sql=false \
'SELECT event_type, COUNT(*) FROM `'"$PROJECT_ID"'.clickstream_analytics.events`
 GROUP BY event_type ORDER BY 2 DESC'
```

## Try it

Open the Cloud Run URL printed by `04_deploy_cloud_run.sh` and ask things like:
- "How many purchases happened in the last hour?"
- "What's the top product by add-to-cart events today?"
- "Which country has the highest conversion rate from view to purchase?"

## Notes on the NL2SQL guardrails

`app/bq_executor.py` enforces:
- Only `SELECT` statements are allowed (regex + Gemini system prompt).
- A `dry_run` is performed first to validate the query and estimate bytes
  scanned before it actually runs (protects against runaway BigQuery cost).
- A `LIMIT` is auto-appended if the generated SQL doesn't include one.
