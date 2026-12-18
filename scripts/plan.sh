#!/usr/bin/env bash
set -euo pipefail
workspace=$(jq -er '.workspace' <<< "$TARGET")
instance=$(jq -er '.instance' <<< "$TARGET")
bucket=$(jq -er '.bucket' <<< "$TARGET")
region=$(jq -er '.state_region' <<< "$TARGET")
deployment="$workspace-$instance"
prefix="s3://$bucket/factory-plans/$GITHUB_REPOSITORY_ID/$GITHUB_RUN_ID/$GITHUB_RUN_ATTEMPT/$workspace/$instance"
plan="$RUNNER_TEMP/iam.tfplan"
code=0
terraform -chdir=terraform plan -input=false -lock-timeout=5m -detailed-exitcode -out="$plan" > /dev/null || code=$?
mkdir -p receipts
case "$code" in
  0)
    jq -n '{status:"unchanged"}' > "receipts/$deployment.json"
    ;;
  2)
    terraform -chdir=terraform show -no-color "$plan" > "$RUNNER_TEMP/review.txt"
    for file in "$plan" "$RUNNER_TEMP/review.txt"; do
      aws s3 cp "$file" "$prefix/${file##*/}" --region "$region" --only-show-errors
    done
    digest=$(sha256sum "$plan" | cut -d' ' -f1)
    review_digest=$(sha256sum "$RUNNER_TEMP/review.txt" | cut -d' ' -f1)
    jq -n --arg review_sha "$review_digest" --arg prefix "$prefix" --arg sha "$digest" \
      '{status:"changed",prefix:$prefix,sha256:$sha,review_sha256:$review_sha}' > "receipts/$deployment.json"
    ;;
  *) exit "$code" ;;
esac
