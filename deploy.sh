#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

echo "Downloading latest tested application..."
docker compose pull app

echo "Starting PostgreSQL database..."
docker compose up -d --wait db

echo "Launching deployed application..."
docker compose run --rm app