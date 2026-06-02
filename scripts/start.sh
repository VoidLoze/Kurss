#!/bin/sh
set -e

uvicorn services.users_service:app --host 0.0.0.0 --port 8001 &
uvicorn services.products_service:app --host 0.0.0.0 --port 8002 &

exec uvicorn gateway.main:app --host 0.0.0.0 --port 8000
