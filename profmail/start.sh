#!/bin/bash
echo "Starting ProfMail..."
echo "UI will be at: http://localhost:8000"
echo ""
uvicorn server:app --host 0.0.0.0 --port 8000 --reload
