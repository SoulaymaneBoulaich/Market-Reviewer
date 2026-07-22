# --- Morocco Product Intelligence Suite Automation (PowerShell) ---
Write-Host "Initializing Morocco Product Intelligence Bot..." -ForegroundColor Cyan

# 1. Set Python Path
$env:PYTHONPATH = ".;$env:PYTHONPATH"

# 2. Check for .env
if (-not (Test-Path ".env")) {
    Write-Host "⚠️ Warning: .env file not found!" -ForegroundColor Yellow
}

# 3. Start the Bot
Write-Host "Connecting to Telegram and Intelligence Layer..." -ForegroundColor Green
python telegram_bot/bot.py
