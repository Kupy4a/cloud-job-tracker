#!/usr/bin/env bash
# End-to-end check on a throwaway local Kubernetes cluster, the same locally and in CI:
# build the image → terraform apply (cluster, then app) → smoke-test through the ingress → destroy.
# The cluster is destroyed even when a step fails.
set -euo pipefail

cd "$(dirname "$0")/.."
TAG="${IMAGE_TAG:-e2e-$(git rev-parse --short HEAD 2>/dev/null || date +%s)}"
BASE="http://cjt.localtest.me:8088"

cleanup() {
  echo "--- destroy"
  terraform -chdir=infra/app destroy -auto-approve -input=false -var "image_tag=$TAG" >/dev/null || true
  terraform -chdir=infra/cluster destroy -auto-approve -input=false >/dev/null || true
}
trap cleanup EXIT

echo "--- build image cloud-job-tracker-api:$TAG"
docker build -q -t "cloud-job-tracker-api:$TAG" .

echo "--- terraform apply"
terraform -chdir=infra/cluster init -input=false >/dev/null
terraform -chdir=infra/app init -input=false >/dev/null
terraform -chdir=infra/cluster apply -auto-approve -input=false >/dev/null
terraform -chdir=infra/app apply -auto-approve -input=false -var "image_tag=$TAG" >/dev/null

echo "--- smoke test"
curl -fsS "$BASE/health/db"; echo
EMAIL="e2e-$RANDOM@example.com"
curl -fsS -o /dev/null -X POST "$BASE/auth/register" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"password\":\"strong-password-1\",\"full_name\":\"E2E\"}"
TOKEN=$(curl -fsS -X POST "$BASE/auth/login" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"password\":\"strong-password-1\"}" | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
curl -fsS -o /dev/null -X POST "$BASE/applications" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"company":"E2E Ltd","position":"DevOps Engineer","status":"applied"}'
TOTAL=$(curl -fsS "$BASE/stats/summary" -H "Authorization: Bearer $TOKEN" | python3 -c 'import json,sys; print(json.load(sys.stdin)["total"])')
[ "$TOTAL" = "1" ] || { echo "expected 1 application, got $TOTAL"; exit 1; }

echo "--- terraform plan shows no drift"
terraform -chdir=infra/app plan -input=false -detailed-exitcode -var "image_tag=$TAG" >/dev/null

echo "E2E PASS"
