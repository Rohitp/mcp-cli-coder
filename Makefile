# Makefile for LLM-Bridge
# This file simplifies common development commands.

# Use .PHONY to ensure these commands run even if a file with the same name exists.
.PHONY: help setup run test

# Default command when you just type "make"
help:
	@echo "Available commands:"
	@echo "  setup  - Creates a virtual environment and installs dependencies."
	@echo "  run    - Starts the FastAPI server with auto-reload on port 5000."
	@echo "  test   - Runs a basic test to check if the /read_file tool is working."

setup:
	@echo "--- Setting up Python virtual environment ---"
	python3 -m venv venv
	@echo "--- Activating environment and installing dependencies ---"
	@/bin/bash -c "source venv/bin/activate; pip install -r requirements.txt"
	@echo "Setup complete. Run 'source venv/bin/activate' to use the environment."

run:
	@echo "Starting FastAPI server at http://127.0.0.1:5000"
	@/bin/bash -c "source venv/bin/activate; uvicorn main:app --reload --port 5000"

