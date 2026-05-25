class StrategyAgent:
    def generate_plan(self, profile: dict) -> list[dict]:
        plan: list[dict] = [
            {
                "action": "standardize_column_names",
                "target_columns": profile["columns"],
                "reason": "Standardize column names for easier downstream use.",
                "risk_level": "low",
            },
            {
                "action": "strip_whitespace",
                "target_columns": profile["categorical_columns"],
                "reason": "Remove leading and trailing whitespace from text values.",
                "risk_level": "low",
            },
        ]

        if profile["duplicate_rows_count"] > 0:
            plan.append(
                {
                    "action": "remove_duplicate_rows",
                    "target_columns": [],
                    "reason": f"Found {profile['duplicate_rows_count']} exact duplicate rows.",
                    "risk_level": "low",
                }
            )

        if profile["empty_rows_count"] > 0:
            plan.append(
                {
                    "action": "drop_empty_rows",
                    "target_columns": [],
                    "reason": f"Found {profile['empty_rows_count']} fully empty rows.",
                    "risk_level": "low",
                }
            )

        if profile["empty_columns"]:
            plan.append(
                {
                    "action": "drop_empty_columns",
                    "target_columns": profile["empty_columns"],
                    "reason": "Drop columns containing only missing values.",
                    "risk_level": "low",
                }
            )

        if profile.get("numeric_like_columns"):
            plan.append(
                {
                    "action": "convert_numeric_like_columns",
                    "target_columns": profile["numeric_like_columns"],
                    "reason": "Convert columns where at least 80% of non-null values appear numeric.",
                    "risk_level": "medium",
                }
            )

        if profile["datetime_like_columns"]:
            plan.append(
                {
                    "action": "convert_datetime_like_columns",
                    "target_columns": profile["datetime_like_columns"],
                    "reason": "Convert likely date columns where at least 80% of non-null values parse as dates.",
                    "risk_level": "medium",
                }
            )

        numeric_candidates = list(dict.fromkeys(profile["numeric_columns"] + profile.get("numeric_like_columns", [])))
        numeric_targets = self._eligible_missing_columns(profile, numeric_candidates)
        if numeric_targets:
            plan.append(
                {
                    "action": "fill_missing_numeric_with_median",
                    "target_columns": numeric_targets,
                    "reason": "Fill numeric missing values with median because missingness is 40% or lower.",
                    "risk_level": "medium",
                }
            )

        categorical_targets = self._eligible_missing_columns(profile, profile["categorical_columns"])
        if categorical_targets:
            plan.append(
                {
                    "action": "fill_missing_categorical_with_mode",
                    "target_columns": categorical_targets,
                    "reason": "Fill categorical missing values with mode because missingness is 40% or lower.",
                    "risk_level": "medium",
                }
            )

        skipped = self._high_missing_columns(profile)
        for column in skipped:
            plan.append(
                {
                    "action": "normalize_categorical_text",
                    "target_columns": [column] if column in profile["categorical_columns"] else [],
                    "reason": f"Warning: {column} has more than 40% missing values, so automatic imputation is skipped.",
                    "risk_level": "low",
                }
            )

        if profile["categorical_columns"]:
            plan.append(
                {
                    "action": "normalize_categorical_text",
                    "target_columns": profile["categorical_columns"],
                    "reason": "Normalize categorical casing and repeated spaces.",
                    "risk_level": "low",
                }
            )

        outlier_columns = [
            column for column, summary in profile["outlier_summary"].items() if summary["outlier_count"] > 0
        ]
        if outlier_columns:
            plan.append(
                {
                    "action": "cap_numeric_outliers_iqr",
                    "target_columns": outlier_columns,
                    "reason": "Cap numeric outliers using IQR bounds without deleting rows.",
                    "risk_level": "medium",
                }
            )

        return [item for item in plan if item["action"] != "normalize_categorical_text" or item["target_columns"]]

    def _eligible_missing_columns(self, profile: dict, columns: list[str]) -> list[str]:
        return [
            column
            for column in columns
            if 0 < profile["missing_percentage_by_column"].get(column, 0) <= 40
        ]

    def _high_missing_columns(self, profile: dict) -> list[str]:
        return [
            column
            for column, percentage in profile["missing_percentage_by_column"].items()
            if percentage > 40
        ]
