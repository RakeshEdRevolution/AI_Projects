#!/usr/bin/env bash
set -euo pipefail

: "${PROJECT_ID:?Set PROJECT_ID first}"
REGION="${REGION:-us-central1}"
SA="nl2sql-app-sa@${PROJECT_ID}.iam.gserviceaccount.com"

# Service account for the web app: needs BigQuery read/query + Vertex AI user
gcloud iam service-accounts create nl2sql-app-sa \
  --display-name="NL2SQL Streamlit app" || echo "service account exists, skipping"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${SA}" --role="roles/bigquery.dataViewer"
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${SA}" --role="roles/bigquery.jobUser"
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${SA}" --role="roles/aiplatform.user"

cd ../app

gcloud run deploy nl2sql-clickstream \
  --source=. \
  --region="$REGION" \
  --service-account="$SA" \
  --set-env-vars="PROJECT_ID=${PROJECT_ID},REGION=${REGION},BQ_DATASET=clickstream_analytics,BQ_TABLE=events" \
  --allow-unauthenticated \
  --memory=1Gi \
  --min-instances=0 \
  --max-instances=3

echo "Deployed. Open the URL printed above to use the app."
