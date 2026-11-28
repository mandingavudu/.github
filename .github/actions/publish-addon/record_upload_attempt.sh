#!/usr/bin/env bash

set -euo pipefail

[[ "$ADDON_REPOSITORY_ID" =~ ^[0-9]+$ && "$RELEASE_TAG" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]
endpoint="repos/$GITHUB_REPOSITORY/deployments"
task="upload/$ADDON_REPOSITORY_ID/$RELEASE_TAG"
attempts=$(gh api --method GET "$endpoint" -f task="$task" -f environment=curseforge -F per_page=1 --jq length)
if [[ "$attempts" != 0 && "$RETRY_UPLOAD" != true ]]; then
  echo "::error::An upload was already attempted for $RELEASE_TAG. Check CurseForge before using Publish with retry-upload."
  exit 1
fi

deployment_id=$(jq -n --arg ref "$GITHUB_SHA" --arg task "$task" '{
    ref: $ref, task: $task, environment: "curseforge",
    auto_merge: false, required_contexts: [], production_environment: false
  }' | gh api "$endpoint" --method POST --input - --jq .id)
[[ "$deployment_id" =~ ^[0-9]+$ ]]
printf 'deployment-id=%s\n' "$deployment_id" >> "$GITHUB_OUTPUT"
