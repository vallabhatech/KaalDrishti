# How to Run KaalDrishti

KaalDrishti is a local rule-based security telemetry lab. This guide runs the Flask API, synthetic event generator, and optional analyst console. It does not install a device sensor or collect real endpoint data.

## Prerequisites

- Python 3.10 or newer
- Git
- Windows PowerShell or Command Prompt

## 1. Clone the repository

```powershell
git clone https://github.com/vallabhatech/KaalDrishti.git
cd KaalDrishti
```

## 2. Create and activate a virtual environment

PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Command Prompt:

```cmd
py -m venv .venv
.venv\Scripts\activate
```

## 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Configure the local lab

Copy `.env.example` to `.env`, then set a development-only API key. Keep the same value for the server and clients.

| Variable | Default | Purpose |
|---|---|---|
| `KAALDRISHTI_API_TOKEN` | empty | Required API key; set a long random value for local use |
| `KAALDRISHTI_ENDPOINT` | `http://127.0.0.1:10000/api/events` | Simulator/GUI ingestion endpoint |
| `KAALDRISHTI_CLIENT` | `local-lab` | Client label attached to generated events |
| `KAALDRISHTI_INTERVAL` | `10` | Seconds between simulator events (minimum 1) |
| `MAX_REQUEST_BYTES` | `65536` | Maximum API request body size |
| `HOST` | `127.0.0.1` | API bind address; local-only by default |
| `PORT` | `10000` | API port |

For a quick PowerShell session, set the token before starting each process:

```powershell
$env:KAALDRISHTI_API_TOKEN = "replace-with-a-long-random-development-token"
```

## 5. Start the API

In Terminal 1:

```powershell
python server.py
```

The API listens at `http://127.0.0.1:10000` by default. Check its health endpoint:

```powershell
Invoke-RestMethod http://127.0.0.1:10000/health
```

## 6. Generate synthetic scenarios

In Terminal 2, set the same API key and run:

```powershell
$env:KAALDRISHTI_API_TOKEN = "replace-with-a-long-random-development-token"
python main.py
```

The simulator sends the five predefined event types repeatedly. Stop it with Ctrl+C. The rule engine matches each scenario by its event type; it does not inspect real processes, network connections, or authentication activity.

## 7. Use the analyst console (optional)

In Terminal 3, set the same API key and launch:

```powershell
$env:KAALDRISHTI_API_TOKEN = "replace-with-a-long-random-development-token"
python control_gui.py
```

Choose a synthetic scenario. The console submits it to the local API and displays the response, including the matched rule details.

## 8. View recent alert records

The endpoint requires the API key:

```powershell
$headers = @{ "X-API-Key" = "replace-with-a-long-random-development-token" }
Invoke-RestMethod -Headers $headers http://127.0.0.1:10000/api/events
```

Records are stored in `data/kaaldrishti.db`. This is local demo storage, not tamper-proof evidence management.

## Automated checks

GitHub Actions is the project's check runner. It runs Ruff separately and compiles/tests the application on Python 3.10, 3.11, 3.12, and 3.13 for each push and pull request. It can also be started manually from the Actions tab. These checks verify code behavior for synthetic test inputs; they are not security efficacy benchmarks.

Optional local developer checks are:

```powershell
python -m compileall -q .
ruff check .
pytest -q
```

## Troubleshooting

### Port already in use

Choose another `PORT` and update `KAALDRISHTI_ENDPOINT` to match.

### API returns 401

Ensure the server and client processes have the same non-empty `KAALDRISHTI_API_TOKEN`.

### GUI cannot connect

Start the API first and confirm that `KAALDRISHTI_ENDPOINT` uses the same host and port. The default is local-only.

## Lab boundary

Only authorized synthetic simulator events are accepted. The application does not capture keystrokes, clipboard contents, camera data, screenshots, credentials, or other user content.
