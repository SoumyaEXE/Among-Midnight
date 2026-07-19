@echo off
echo Starting Midnight Bridge and Among Midnight Game Services...
echo.

echo [1/3] Launching Midnight Bridge...
start "Terminal 1: Midnight Bridge" cmd /k "cd midnight-bridge && npm run build && node dist/index.js"

echo [2/3] Launching Game Server...
start "Terminal 2: Multiplayer Server" cmd /k "python server.py"

echo [3/3] Launching Pygame Client...
start "Terminal 3: Pygame Client" cmd /k "python main.py"

echo.
echo All services launched in separate windows!
echo Make sure to open http://127.0.0.1:8088/audit in your browser side-by-side for the demo video.
pause
