#!/usr/bin/env bash
# Deploys the API to Cloud Run with hard limits that keep a demo inside the free tier:
#   - scales to zero when idle (min-instances 0) and never above one instance;
#   - CPU is billed only while a request is being handled (request-based billing);
#   - requests that hang are cut after 30 seconds.
# Secrets are read from Secret Manager; nothing secret is passed on the command line.
set -euo pipefail

SERVICE="cloud-job-tracker-api"
REGION="${REGION:-europe-west1}"

gcloud run deploy "$SERVICE" \
  --source . \
  --region "$REGION" \
  --allow-unauthenticated \
  --min-instances 0 \
  --max-instances 1 \
  --concurrency 20 \
  --cpu 1 \
  --memory 512Mi \
  --timeout 30 \
  --cpu-throttling \
  --update-env-vars ENVIRONMENT=production \
  --update-secrets DATABASE_URL=cjt-database-url:latest,JWT_SECRET=cjt-jwt-secret:latest
