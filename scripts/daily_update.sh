#!/usr/bin/env bash
# Daily local mirror sync for the production host:
# pull the GitHub Actions-authoritative data from origin/main -> rebuild Docker image -> restart container.
#
# IMPORTANT (2026-12-24): this host must NOT run `pipelines.cli collect` locally.
# A second writer produced uncommitted data/intelligence/*.json that diverged
# from GitHub Pages and desynchronized derived reports, breaking CI validation.
# All collection now happens exclusively in .github/workflows/radar-collect.yml
# (every 3 hours); this host only mirrors the published repository.
set -uo pipefail

cd "$(dirname "$0")/.." || exit 1
mkdir -p logs
LOG="logs/daily-$(date +%Y%m%d).log"

{
  echo "=== daily mirror sync $(date -Is) ==="
  git fetch origin main || { echo "FETCH FAILED"; exit 1; }
  git checkout -- data/intelligence docs/radar docs/governance || true
  if ! git merge --ff-only origin/main; then
    echo "MERGE FAILED (local edits present); refusing to diverge"
    exit 1
  fi
  python3 -m pipelines.cli validate || { echo "VALIDATE FAILED"; exit 1; }
  docker build -t uwine:v0.0.1-a --build-arg SITE_URL="${SITE_URL:-http://111.119.195.51:9989}" . || { echo "BUILD FAILED"; exit 1; }
  docker rm -f uwine >/dev/null 2>&1 || true
  docker run -d --name uwine --restart unless-stopped -p "${PORT:-9989}:9989" uwine:v0.0.1-a || { echo "RUN FAILED"; exit 1; }
  sleep 3
  curl -s -o /dev/null -w "radar http %{http_code}\n" --max-time 10 "http://127.0.0.1:${PORT:-9989}/radar/"
  echo "=== done $(date -Is) ==="
} >>"$LOG" 2>&1

tail -20 "$LOG"
