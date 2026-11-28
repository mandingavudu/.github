#!/usr/bin/env bash

set -euo pipefail

[[ "$RELEASE_TAG" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]
git switch --detach "refs/tags/$RELEASE_TAG"

# BigWigs selects a tag at HEAD. Keep the requested one when a commit has aliases.
tags=$(git tag --points-at HEAD)
while IFS= read -r tag; do
  if [[ "$tag" != "$RELEASE_TAG" ]]; then
    git update-ref -d "refs/tags/$tag"
  fi
done <<< "$tags"
