#!/bin/bash
# WorldWise Startup Script
# Starts both the FastAPI backend and Vite frontend

cd "$(dirname "$0")"

FRONTEND_PORT=5173
BACKEND_PORT=8000

echo "🌍 Starting WorldWise..."

# Free up the ports first
echo "🔧 Ensuring ports are available..."
lsof -ti:$BACKEND_PORT | xargs kill -9 2>/dev/null || true
lsof -ti:$FRONTEND_PORT | xargs kill -9 2>/dev/null || true
sleep 1

# Start backend in background
echo "📡 Starting backend on port $BACKEND_PORT..."
uv run uvicorn backend.app.main:app --reload --port $BACKEND_PORT &
BACKEND_PID=$!

# Wait for backend to be ready
sleep 3

# Start frontend
echo "🖥️  Starting frontend on port $FRONTEND_PORT..."
cd web && npm run dev -- --port $FRONTEND_PORT &
FRONTEND_PID=$!

# Handle cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down WorldWise..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    pkill -P $BACKEND_PID 2>/dev/null
    pkill -P $FRONTEND_PID 2>/dev/null
    exit 0
}

trap cleanup SIGINT SIGTERM EXIT

sleep 5

echo ""
echo "✅ WorldWise is running!"
echo "   Frontend: http://localhost:$FRONTEND_PORT"
echo "   Backend:  http://localhost:$BACKEND_PORT"
echo "   API Docs: http://localhost:$BACKEND_PORT/docs"
echo ""

# Keep the script running
wait
