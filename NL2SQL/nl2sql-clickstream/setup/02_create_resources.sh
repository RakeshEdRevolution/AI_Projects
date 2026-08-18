#!/usr/bin/env bash
set -euo pipefail

: "${PROJECT_ID:?Set PROJECT_ID first}"
REGION="${REGION:-us-central1}"
DATASET="clickstream_analytics"
TOPIC="clickstream-events"
SA_NAME="nl2sql-ingest-sa"

echo "== BigQuery dataset & table =="
bq mk --dataset --location="$REGION" "${PROJECT_ID}:${DATASET}" || echo "dataset exists, skipping"
bq query --use_legacy_sql=false < ../sql/create_dataset.sql

echo "== Pub/Sub topic =="
gcloud pubsub topics create "$TOPIC" || echo "topic exists, skipping"

echo "== Service account for the ingestion function =="
gcloud iam service-accounts create "$SA_NAME" \
  --display-name="NL2SQL ingestion function" || echo "service account exists, skipping"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/bigquery.dataEditor"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/bigquery.jobUser"

echo "Resources ready: dataset=$DATASET topic=$TOPIC"
