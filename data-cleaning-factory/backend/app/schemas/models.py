from pydantic import BaseModel, Field


class CleaningPlanItem(BaseModel):
    action: str
    target_columns: list[str] = Field(default_factory=list)
    reason: str
    risk_level: str


class ValidationSummary(BaseModel):
    status: str
    checks: dict
    warnings: list[str] = Field(default_factory=list)
    summary: str


class CleaningResponse(BaseModel):
    original_shape: list[int]
    cleaned_shape: list[int]
    quality_score_before: int
    quality_score_after: int
    cleaning_plan: list[CleaningPlanItem]
    validation_summary: ValidationSummary
    report: dict
    output_file_paths: dict[str, str]
