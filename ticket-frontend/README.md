# Ticket Management Frontend

React + Vite + TypeScript frontend for the Day 10 FastAPI Ticket Management API.

## Tech Stack

- React 19
- TypeScript
- Vite
- Fetch API
- CSS

## Environment Setup

Copy `.env.example` to `.env` if you want to customize the API URL:

```bash
cp .env.example .env
```

Default API URL:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## Running the Frontend

```bash
cd ticket-frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:5173`.

## Production Build

```bash
npm run build
```

## Playwright End-to-End Test

The Chromium workflow test requires an employee account in the isolated E2E
database. In a first PowerShell terminal, start the existing E2E helper and
provide an employee name, email, and password when prompted:

```powershell
cd ticket-api
$env:E2E_API_PORT = "8001"
uv run python run_e2e.py
```

Keep that API process running. In a second PowerShell terminal, enter the same
email and password and run the test:

```powershell
cd ticket-frontend
$env:E2E_USERNAME = Read-Host "Browser-test employee email"
$securePassword = Read-Host -AsSecureString "Browser-test employee password"
$env:E2E_PASSWORD = (New-Object System.Net.NetworkCredential("", $securePassword)).Password
$env:E2E_API_URL = "http://127.0.0.1:8001"
npm exec -- playwright test --project=chromium --workers=1
```

The test creates a uniquely named ticket and deletes it after the workflow. The
Playwright configuration starts the frontend at `http://127.0.0.1:5174` and
uses `E2E_API_URL` for both browser requests and cleanup.
`E2E_API_URL` defaults to `http://127.0.0.1:8000`; `E2E_BASE_URL` defaults to
`http://127.0.0.1:5174`.
`E2E_API_PORT` defaults to `8000`; use the same port for `E2E_API_URL`.
