#!/bin/sh
# Starts a SEPARATE uvicorn server (port 8099) inside the `api` container,
# pointed at the throwaway bench MySQL DB, mirroring prod's worker count
# (`backend/start.prod.sh` runs `uvicorn app.main:app --workers 2`, no
# --reload). Runs ALONGSIDE the existing dev --reload server on :8000 without
# touching it. Must be launched with `cd /app` already done by the caller.
#
# Usage (from host): docker compose exec -T api sh /tmp/start-bench-uvicorn.sh
set -e
export DB_HOST=procurement-bench-db
export DB_PORT=3306
export DB_USER=root
export DB_PASSWORD=bench_root_pw
export DB_NAME=procurement
cd /app
nohup uvicorn app.main:app --host 0.0.0.0 --port 8099 --workers 2 \
  > /tmp/uvicorn-bench.log 2>&1 &
echo "started pid=$!"
disown || true
