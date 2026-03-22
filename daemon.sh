#!/bin/bash

# Scri-Kitty Daemon Control Script

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_FILE="$SCRIPT_DIR/.scri-kitty.pid"
LOG_FILE="$SCRIPT_DIR/.scri-kitty.log"

start() {
    if [ -f "$PID_FILE" ] && kill -0 $(cat "$PID_FILE") 2>/dev/null; then
        echo "❌ Scri-Kitty is already running (PID: $(cat $PID_FILE))"
        return 1
    fi
    
    echo "🚀 Starting Scri-Kitty..."
    cd "$SCRIPT_DIR"
    
    # Ensure venv exists
    if [ ! -d ".venv" ]; then
        echo "📦 Installing dependencies..."
        uv sync
    fi
    
    # Start in background
    nohup .venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 > "$LOG_FILE" 2>&1 &
    echo $! > "$PID_FILE"
    
    sleep 2
    
    if kill -0 $(cat "$PID_FILE") 2>/dev/null; then
        echo "✅ Scri-Kitty started (PID: $(cat $PID_FILE))"
        echo "🌐 http://localhost:8000"
        echo "📚 http://localhost:8000/docs"
    else
        echo "❌ Failed to start Scri-Kitty"
        cat "$LOG_FILE"
        return 1
    fi
}

stop() {
    if [ ! -f "$PID_FILE" ]; then
        echo "⚠️  Scri-Kitty is not running (no PID file)"
        return 1
    fi
    
    PID=$(cat "$PID_FILE")
    if kill -0 "$PID" 2>/dev/null; then
        echo "🛑 Stopping Scri-Kitty (PID: $PID)..."
        kill "$PID"
        sleep 2
        if kill -0 "$PID" 2>/dev/null; then
            kill -9 "$PID"
        fi
        rm -f "$PID_FILE"
        echo "✅ Scri-Kitty stopped"
    else
        echo "⚠️  Process not found, cleaning up PID file"
        rm -f "$PID_FILE"
    fi
}

restart() {
    stop
    sleep 1
    start
}

status() {
    if [ -f "$PID_FILE" ] && kill -0 $(cat "$PID_FILE") 2>/dev/null; then
        echo "✅ Scri-Kitty is running (PID: $(cat $PID_FILE))"
        echo "🌐 http://localhost:8000"
        echo "📚 http://localhost:8000/docs"
        return 0
    else
        echo "❌ Scri-Kitty is not running"
        return 1
    fi
}

logs() {
    if [ -f "$LOG_FILE" ]; then
        tail -f "$LOG_FILE"
    else
        echo "⚠️  No log file found"
    fi
}

case "${1:-status}" in
    start) start ;;
    stop) stop ;;
    restart) restart ;;
    status) status ;;
    logs|log) logs ;;
    *) 
        echo "Usage: $0 {start|stop|restart|status|logs}"
        echo ""
        echo "Commands:"
        echo "  start   - Start Scri-Kitty in background"
        echo "  stop    - Stop Scri-Kitty"
        echo "  restart - Restart Scri-Kitty"
        echo "  status  - Check if running"
        echo "  logs    - View logs (tail -f)"
        exit 1
        ;;
esac
