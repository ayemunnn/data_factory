# Data Cleaning Factory Backend

FastAPI backend for the local Data Cleaning Factory MVP.

## Run From This Folder

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

On macOS/Linux:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The command must be run from the `backend` folder so `app.main:app` resolves correctly.

## Endpoints

- `GET /` health/status
- `POST /profile` upload CSV and return a profile
- `POST /clean` upload CSV and run the full cleaning workflow
- `GET /download/{filename}` download generated outputs
