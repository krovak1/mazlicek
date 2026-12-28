#!/usr/bin/env bash
set -euo pipefail
VERZE=$(gh release view --repo "$GITHUB_REPOSITORY" --json tagName -q .tagName); export VERZE="${VERZE#v}"
cd .
chmod +x gradlew; ./gradlew --no-daemon bundleRelease
cp app/build/outputs/bundle/release/app-release.aab "$GITHUB_WORKSPACE/vystup-play/app.aab"
