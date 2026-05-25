from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.agents.cleaning_agent import CleaningAgent
from app.agents.profiler_agent import ProfilerAgent
from app.agents.report_agent import ReportAgent
from app.agents.strategy_agent import StrategyAgent
from app.agents.validation_agent import ValidationAgent
from app.core.config import ALLOWED_EXTENSIONS, MAX_UPLOAD_MB, OUTPUT_DIR
from app.core.utils import (
    generate_timestamped_filename,
    read_csv_upload,
    save_dataframe_csv,
    save_json,
)

app = FastAPI(title="Data Cleaning Factory", version="0.1.0")


def _validate_upload(file: UploadFile, file_bytes: bytes) -> None:
    extension = Path(file.filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")
    if len(file_bytes) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File exceeds {MAX_UPLOAD_MB} MB upload limit.")


async def _read_uploaded_dataframe(file: UploadFile):
    file_bytes = await file.read()
    _validate_upload(file, file_bytes)
    try:
        return read_csv_upload(file_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read CSV file: {exc}") from exc


@app.get("/")
def root():
    return {"app": "Data Cleaning Factory", "status": "running"}


@app.post("/profile")
async def profile_dataset(file: UploadFile = File(...)):
    df = await _read_uploaded_dataframe(file)
    return ProfilerAgent().profile(df)


@app.post("/clean")
async def clean_dataset(file: UploadFile = File(...)):
    df = await _read_uploaded_dataframe(file)

    profiler = ProfilerAgent()
    strategy_agent = StrategyAgent()
    cleaning_agent = CleaningAgent()
    validation_agent = ValidationAgent()
    report_agent = ReportAgent()

    before_profile = profiler.profile(df)
    plan = strategy_agent.generate_plan(before_profile)
    cleaned_df, cleaning_log, script = cleaning_agent.clean(df, plan)
    after_profile = profiler.profile(cleaned_df)
    validation = validation_agent.validate(df, cleaned_df, before_profile, after_profile, cleaning_log)
    report = report_agent.generate_report(
        before_profile=before_profile,
        after_profile=after_profile,
        cleaning_plan=plan,
        cleaning_log=cleaning_log,
        validation_summary=validation,
    )

    cleaned_name = generate_timestamped_filename("cleaned_dataset", "csv")
    report_name = generate_timestamped_filename("cleaning_report", "json")
    script_name = generate_timestamped_filename("cleaning_script", "py")

    cleaned_path = OUTPUT_DIR / cleaned_name
    report_path = OUTPUT_DIR / report_name
    script_path = OUTPUT_DIR / script_name

    save_dataframe_csv(cleaned_df, cleaned_path)
    save_json(report, report_path)
    script_path.write_text(script, encoding="utf-8")

    return {
        "original_shape": list(df.shape),
        "cleaned_shape": list(cleaned_df.shape),
        "quality_score_before": before_profile["quality_score"],
        "quality_score_after": after_profile["quality_score"],
        "cleaning_plan": plan,
        "validation_summary": validation,
        "report": report,
        "output_file_paths": {
            "cleaned_csv": f"/download/{cleaned_name}",
            "json_report": f"/download/{report_name}",
            "python_script": f"/download/{script_name}",
        },
    }


@app.get("/download/{filename}")
def download_file(filename: str):
    safe_name = Path(filename).name
    path = OUTPUT_DIR / safe_name
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="File not found.")
    return FileResponse(path, filename=safe_name)
