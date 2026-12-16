#!/usr/bin/env bash
# Daily Radar update for the local production host:
# collect -> validate -> test -> rebuild Docker image -> restart container.
# Installed via crontab (see deploy/crontab.example) or systemd timer
# (deploy/uwine-daily.service + .timer on conventional Linux hosts).
set -uo pipefail

cd "$(dirname "$0")/.." || exit 1
mkdir -p logs
LOG="logs/daily-$(date +%Y%m%d).log"

{
  echo "=== daily update $(date -Is) ==="
  python3 -m pipelines.cli collect || { echo "COLLECT FAILED"; exit 1; }
  python3 -m pipelines.cli validate || { echo "VALIDATE FAILED"; exit 1; }
  python3 -m unittest discover -s tests 2>&1 | tail -5
  docker build -t uwine:v0.0.1-a --build-arg SITE_URL="${SITE_URL:-http://111.119.195.51:9989}" . || { echo "BUILD FAILED"; exit 1; }
  docker rm -f uwine >/dev/null 2>&1 || true
  docker run -d --name uwine --restart unless-stopped -p "${PORT:-9989}:9989" uwine:v0.0.1-a || { echo "RUN FAILED"; exit 1; }
  sleep 3
  curl -s -o /dev/null -w "radar http %{http_code}\n" --max-time 10 "http://127.0.0.1:${PORT:-9989}/radar/"
  echo "=== done $(date -Is) ==="
} >>"$LOG" 2>&1

tail -20 "$LOG"
