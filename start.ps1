python backend\ml\train.py
Start-Process powershell -ArgumentList '-NoExit', '-Command', 'Set-Location ""$PWD\backend""; python -m uvicorn app.main:app --host 127.0.0.1 --port 8000'
Start-Process powershell -ArgumentList '-NoExit', '-Command', 'Set-Location ""$PWD\frontend""; npm.cmd run dev -- --host 127.0.0.1'
