#!/usr/bin/env bash
set -euo pipefail

: "${PROJECT_ID:?Set PROJECT_ID first, e.g. export PROJECT_ID=my-project}"

gcloud config set project "$PROJECT_ID"

gcloud services enable \
  pubsub.googleapis.com \
  bigquery.googleapis.com \
  run.googleapis.com \
  cloudfunctions.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  aiplatform.googleapis.com \
  eventarc.googleapis.com

echo "APIs enabled for project $PROJECT_ID"
