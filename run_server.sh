#!/bin/bash

# Gemini MCP Server Runner
# Usage: ./run_server.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Activate virtual environment
source venv/bin/activate

# Set Python path and run server
PYTHONPATH="$SCRIPT_DIR/src" python src/main.py "$@"