#!/bin/bash
echo "Starting Corporate AI Council System..."

# Function to kill background processes on exit
cleanup() {
    echo "Shutting down servers..."
    kill $(jobs -p)
}
trap cleanup EXIT

# Start Backend
echo "Starting Backend (Port 8000)..."
python3 -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

# Wait for backend
sleep 2

# Start Frontend
echo "Starting Frontend (Port 5173)..."
cd frontend
npm run dev

# Wait for backend to finish (which is never, unless user Ctrl+C)
wait $BACKEND_PID
