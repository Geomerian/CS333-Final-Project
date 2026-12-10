#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

IMAGE="ghcr.io/geomerian/cs333-final-project:deployment"

echo "Automatic deployment agent started."
echo "Monitoring GitHub Container Registry..."

while true; do

    if docker pull "$IMAGE" > /dev/null 2>&1; then

        NEW_IMAGE=$(docker image inspect \
            "$IMAGE" --format '{{.Id}}')

        CONTAINER=$(docker compose ps -q app)

        CURRENT_IMAGE=""

        if [ -n "$CONTAINER" ]; then
            CURRENT_IMAGE=$(docker inspect \
                "$CONTAINER" --format '{{.Image}}')
        fi

        if [ "$NEW_IMAGE" != "$CURRENT_IMAGE" ]; then

            echo "Deploying approved application image..."

            docker compose up -d --wait db
            docker compose up -d --no-deps --force-recreate app

            echo "Deployment completed."
            echo "Deployed image: $NEW_IMAGE"
            date

        fi

    fi

    sleep 15

done