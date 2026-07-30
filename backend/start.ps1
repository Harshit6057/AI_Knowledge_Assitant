# Enterprise AI Knowledge Hub - Backend Startup Script
# Sets required env vars BEFORE Python loads to prevent TensorFlow import conflicts

$env:USE_TF = "0"
$env:TF_CPP_MIN_LOG_LEVEL = "3"
$env:TF_ENABLE_ONEDNN_OPTS = "0"

Write-Host "Starting Enterprise AI Knowledge Hub backend..." -ForegroundColor Cyan
uvicorn main:app --reload --port 8000 --host 0.0.0.0
