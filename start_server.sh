#!/bin/bash

# Production server startup script for ADK 2.0 agent
# Supports both production (Gunicorn) and development (Uvicorn) modes

set -e

APP_MODULE="app.main:app"
HOST="0.0.0.0"
PORT="8000"
LOG_CONFIG="logging.conf"

cd /app/src || cd src

if [ "$1" = "local" ]; then
    echo "Starting in DEVELOPMENT mode..."
    echo "Using Uvicorn with auto-reload"

    exec uvicorn ${APP_MODULE} \
        --host ${HOST} \
        --port ${PORT} \
        --log-config ${LOG_CONFIG} \
        --reload
else
    echo "Starting in PRODUCTION mode..."
    echo "Using Gunicorn with Uvicorn workers"

    if command -v ddtrace-run &> /dev/null; then
        echo "Datadog tracing enabled"
        COMMAND_PREFIX="ddtrace-run"
    else
        echo "Datadog tracing not available (ddtrace-run not found)"
        COMMAND_PREFIX=""
    fi

    exec ${COMMAND_PREFIX} gunicorn ${APP_MODULE} \
        --bind ${HOST}:${PORT} \
        --worker-class uvicorn.workers.UvicornWorker \
        --workers 1 \
        --timeout 600 \
        --access-logfile - \
        --log-config ${LOG_CONFIG}
fi
