from app.cleaning.rules import standardize_column_names


class ValidationAgent:
    def validate(self, original_df, cleaned_df, before_profile: dict, after_profile: dict, cleaning_log: list[dict]) -> dict:
        checks = {
            "no_complete_data_wipe": cleaned_df.shape[0] > 0 and cleaned_df.shape[1] > 0,
            "row_count_change": int(cleaned_df.shape[0] - original_df.shape[0]),
            "column_count_change": int(cleaned_df.shape[1] - original_df.shape[1]),
            "duplicate_reduction": before_profile["duplicate_rows_count"] - after_profile["duplicate_rows_count"],
            "missing_value_reduction": sum(before_profile["missing_values_by_column"].values())
            - sum(after_profile["missing_values_by_column"].values()),
            "data_type_improvements": self._type_improvement_count(before_profile, after_profile),
            "quality_score_improvement": after_profile["quality_score"] - before_profile["quality_score"],
            "failed_cleaning_steps": [item for item in cleaning_log if item["status"] == "failed"],
        }

        warnings = []
        if not checks["no_complete_data_wipe"]:
            warnings.append("Cleaned dataset has no rows or no columns.")
        row_loss_ratio = (original_df.shape[0] - cleaned_df.shape[0]) / max(original_df.shape[0], 1)
        if row_loss_ratio > 0.2:
            warnings.append("More than 20% of rows were removed.")
        standardized_original_columns = set(standardize_column_names(original_df).columns)
        dropped_columns = standardized_original_columns - set(cleaned_df.columns)
        if dropped_columns:
            warnings.append(f"Dropped columns: {sorted(dropped_columns)}")
        if checks["failed_cleaning_steps"]:
            warnings.append("One or more cleaning steps failed but the workflow continued.")

        if not checks["no_complete_data_wipe"]:
            status = "failed"
        elif warnings:
            status = "warning"
        else:
            status = "passed"

        return {
            "status": status,
            "checks": checks,
            "warnings": warnings,
            "summary": (
                f"Validation {status}. Quality score changed from "
                f"{before_profile['quality_score']} to {after_profile['quality_score']}."
            ),
        }

    def _type_improvement_count(self, before_profile: dict, after_profile: dict) -> int:
        before_issues = set(before_profile.get("numeric_like_columns", [])) | set(before_profile.get("datetime_like_columns", []))
        after_issues = set(after_profile.get("numeric_like_columns", [])) | set(after_profile.get("datetime_like_columns", []))
        return len(before_issues - after_issues)
