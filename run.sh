#!/bin/bash
echo "Starting Corporate AI Council API..."
echo "Open your browser to http://127.0.0.1:8000/docs to see the interactive API documentation."
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
