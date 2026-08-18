#!/usr/bin/env bash
set -euo pipefail

: "${PROJECT_ID:?Set PROJECT_ID first}"
REGION="${REGION:-us-central1}"
TOPIC="clickstream-events"
SA="nl2sql-ingest-sa@${PROJECT_ID}.iam.gserviceaccount.com"

cd ../functions/ingest_to_bq

gcloud functions deploy ingest-clickstream-to-bq \
  --gen2 \
  --runtime=python312 \
  --region="$REGION" \
  --source=. \
  --entry-point=ingest_clickstream_event \
  --trigger-topic="$TOPIC" \
  --service-account="$SA" \
  --set-env-vars="PROJECT_ID=${PROJECT_ID},BQ_DATASET=clickstream_analytics,BQ_TABLE=events" \
  --memory=256Mi \
  --timeout=60s

echo "Ingestion function deployed, subscribed to topic: $TOPIC"
