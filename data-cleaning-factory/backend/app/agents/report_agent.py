class ReportAgent:
    def generate_report(
        self,
        before_profile: dict,
        after_profile: dict,
        cleaning_plan: list[dict],
        cleaning_log: list[dict],
        validation_summary: dict,
    ) -> dict:
        issues = []
        if sum(before_profile["missing_values_by_column"].values()):
            issues.append("Missing values detected")
        if before_profile["duplicate_rows_count"]:
            issues.append("Duplicate rows detected")
        if before_profile["empty_columns"]:
            issues.append("Empty columns detected")
        if before_profile.get("numeric_like_columns") or before_profile.get("datetime_like_columns"):
            issues.append("Likely type conversion opportunities detected")
        if any(item["outlier_count"] > 0 for item in before_profile["outlier_summary"].values()):
            issues.append("Numeric outliers detected")

        actions_taken = [
            {
                "action": item["action"],
                "target_columns": item["target_columns"],
                "status": item["status"],
                "message": item["message"],
            }
            for item in cleaning_log
        ]

        return {
            "title": "Data Cleaning Factory Report",
            "dataset_summary": {
                "original_rows": before_profile["row_count"],
                "original_columns": before_profile["column_count"],
                "cleaned_rows": after_profile["row_count"],
                "cleaned_columns": after_profile["column_count"],
            },
            "issues_detected": issues,
            "cleaning_actions_taken": actions_taken,
            "validation_summary": validation_summary,
            "before_after_metrics": {
                "quality_score_before": before_profile["quality_score"],
                "quality_score_after": after_profile["quality_score"],
                "missing_values_before": sum(before_profile["missing_values_by_column"].values()),
                "missing_values_after": sum(after_profile["missing_values_by_column"].values()),
                "duplicates_before": before_profile["duplicate_rows_count"],
                "duplicates_after": after_profile["duplicate_rows_count"],
            },
            "recommendations": self._recommendations(after_profile, validation_summary),
            "portfolio_summary": (
                "Built a local multi-agent data cleaning workflow that profiles CSV files, generates an explainable "
                "safe cleaning plan, applies predefined pandas transformations, validates before/after quality, and "
                "exports a cleaned dataset, JSON report, and reproducible Python script."
            ),
            "cleaning_plan": cleaning_plan,
        }

    def _recommendations(self, after_profile: dict, validation_summary: dict) -> list[str]:
        recommendations = []
        high_missing = [
            column
            for column, percentage in after_profile["missing_percentage_by_column"].items()
            if percentage > 40
        ]
        if high_missing:
            recommendations.append(f"Review high-missing columns manually before modeling: {high_missing}.")
        if validation_summary["status"] != "passed":
            recommendations.append("Review validation warnings before using the dataset in production workflows.")
        if not recommendations:
            recommendations.append("Dataset is ready for local exploratory analysis or downstream feature engineering.")
        return recommendations
