#!/bin/sh
# Exactly one process/instance: the shared JSON store uses an in-process lock.
exec python -m uvicorn app:app --host 0.0.0.0 --port 8000 --workers 1
