Start-Process powershell -ArgumentList '-NoExit', '-Command', 'wsl -e bash -ic "cd \"/mnt/c/Users/User/Web Dev/Among-Midnight/midnight-bridge\" && npm run dev"'
Start-Process powershell -ArgumentList '-NoExit', '-Command', 'wsl -e bash -ic "cd \"/mnt/c/Users/User/Web Dev/Among-Midnight\" && python3 server.py"'
Start-Process powershell -ArgumentList '-NoExit', '-Command', 'wsl -e bash -ic "cd \"/mnt/c/Users/User/Web Dev/Among-Midnight\" && python3 main.py"'
