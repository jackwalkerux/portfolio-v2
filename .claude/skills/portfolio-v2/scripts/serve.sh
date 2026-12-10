#!/bin/bash
# Serves the repo's parent folder on :8766, so the site is at http://localhost:8766/portfolio-v2/
# (the <base href="/portfolio-v2/"> needs that path). Does nothing if it's already running.
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
if curl -s -o /dev/null -w "%{http_code}" http://localhost:8766/portfolio-v2/ 2>/dev/null | grep -q 200; then
  echo "already running: http://localhost:8766/portfolio-v2/"; exit 0
fi
cd "$(dirname "$REPO")" && (setsid nohup python3 -m http.server 8766 >/dev/null 2>&1 &)
sleep 1
echo "serving $(dirname "$REPO") at http://localhost:8766/$(basename "$REPO")/"
