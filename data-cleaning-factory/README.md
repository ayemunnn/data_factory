# Data Cleaning Factory

Data Cleaning Factory is a local MVP multi-agent orchestration app for safe CSV cleaning. A user uploads a dataset, the backend profiles quality issues, generates an explainable cleaning plan, applies predefined pandas cleaning functions, validates the result, and exports a cleaned CSV, JSON report, and reproducible Python script.

## Features

- CSV upload and dataset profiling
- Explainable rule-based cleaning plan
- Safe predefined cleaning actions only
- Duplicate, missing value, whitespace, column name, type conversion, and outlier handling
- Before/after quality scoring
- Validation summary with warnings
- Local file outputs in `backend/app/outputs`
- Streamlit UI for demo-friendly local use

## Architecture

- `ProfilerAgent`: detects data quality issues and computes a quality score
- `StrategyAgent`: converts profile findings into a safe cleaning plan
- `CleaningAgent`: applies the plan through a registry of approved cleaning functions
- `ValidationAgent`: compares original and cleaned datasets
- `ReportAgent`: generates a JSON-ready report for users and portfolio documentation

## Agent Workflow

1. Upload CSV
2. Profile dataset
3. Generate cleaning strategy
4. Execute safe cleaning functions
5. Validate before/after results
6. Save outputs and return download links

## Tech Stack

- Backend: FastAPI
- Frontend: Streamlit
- Data processing: pandas, numpy
- Validation: internal checks
- Outputs: CSV, JSON, Python script
- Python: 3.11+

## Quick Start

Open two terminals from the project root.

## Run Backend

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

## Run Frontend

```powershell
cd frontend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

On macOS/Linux:

```bash
cd frontend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The frontend expects the backend at `http://localhost:8000`. To override it, set the `API_BASE_URL` environment variable before starting Streamlit.

## Demo Dataset

Use `sample_data/messy_customers.csv` to demo the full workflow. It contains messy column names, whitespace, missing values, duplicate rows, numeric values stored as strings, mixed date formats, inconsistent categorical casing, outliers, and an empty column.

## API Endpoints

- `GET /`: app name and status
- `POST /profile`: upload CSV and return dataset profile
- `POST /clean`: upload CSV and run the full cleaning workflow
- `GET /download/{filename}`: download generated output files

## Sample Screenshots

Screenshots can be added here after running the Streamlit MVP locally.

## Future Improvements

- Human approval toggles for medium-risk cleaning steps
- Optional LLM-generated narrative summaries, never executable code
- Richer schema validation with Pandera
- More file types such as Excel
- Saved job history with a lightweight database
- Authentication and deployment once the local workflow is stable
