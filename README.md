# Private Cloud Sandbox Server

This repository contains the program for the other laptop, which acts as the private cloud sandbox server.

The user laptop runs `client_interceptor.py` from the main CyberShield project. This repository is for Laptop 2 only.

## Run On Laptop 2

```powershell
cd sandbox_server
powershell -ExecutionPolicy Bypass -File .\Start-SandboxServer.ps1
```

The server starts on port `8000` and accepts files from the user laptop.

## API

- `POST /upload`
- `POST /delete/{filename}`

## Firewall

Run this once on Laptop 2 in PowerShell as Administrator:

```powershell
New-NetFirewallRule -DisplayName "Private Cloud Sandbox FastAPI 8000" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8000 -Profile Private
```
