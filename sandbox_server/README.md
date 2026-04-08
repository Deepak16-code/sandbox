# Cloud Laptop Sandbox Server

This folder is the only program needed on the other laptop.

The other laptop acts as the private cloud server. It receives files from the user laptop, stores them temporarily in `uploads`, simulates sandbox analysis, returns a verdict, and deletes the temporary file when the user laptop sends the cleanup request.

## Run On The Other Laptop

Open PowerShell in this folder:

```powershell
.\Start-SandboxServer.ps1
```

If PowerShell blocks the script, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\Start-SandboxServer.ps1
```

The server will start on:

```text
http://0.0.0.0:8000
```

From the user laptop, connect using the cloud laptop's WiFi IPv4 address:

```text
http://192.168.X.X:8000
```

## Manual Commands

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

## Firewall Rule

Run this once on the cloud laptop in PowerShell as Administrator:

```powershell
New-NetFirewallRule -DisplayName "Private Cloud Sandbox FastAPI 8000" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8000 -Profile Private
```

## API

- `POST /upload`
- `POST /delete/{filename}`
