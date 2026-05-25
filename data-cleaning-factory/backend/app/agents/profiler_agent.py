import re
from typing import Any

import numpy as np
import pandas as pd


class ProfilerAgent:
    def profile(self, df: pd.DataFrame) -> dict[str, Any]:
        row_count, column_count = df.shape
        missing_counts = df.isna().sum()
        total_cells = max(row_count * column_count, 1)

        empty_columns = [column for column in df.columns if df[column].isna().all()]
        empty_rows_count = int(df.isna().all(axis=1).sum())
        duplicate_rows_count = int(df.duplicated().sum())

        numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_columns = df.select_dtypes(include=["object", "category", "string"]).columns.tolist()
        datetime_like_columns = self._detect_datetime_like_columns(df)
        possible_id_columns = self._detect_possible_id_columns(df)
        constant_columns = [column for column in df.columns if df[column].nunique(dropna=True) <= 1]
        high_cardinality_columns = self._detect_high_cardinality_columns(df)
        numeric_like_columns = self._detect_numeric_like_columns(df)
        outlier_summary = self._outlier_summary(df, numeric_columns)

        profile = {
            "row_count": int(row_count),
            "column_count": int(column_count),
            "columns": df.columns.tolist(),
            "dtypes": {column: str(dtype) for column, dtype in df.dtypes.items()},
            "missing_values_by_column": {column: int(value) for column, value in missing_counts.items()},
            "missing_percentage_by_column": {
                column: round(float((missing_counts[column] / row_count) * 100), 2) if row_count else 0.0
                for column in df.columns
            },
            "duplicate_rows_count": duplicate_rows_count,
            "empty_columns": empty_columns,
            "empty_rows_count": empty_rows_count,
            "numeric_columns": numeric_columns,
            "categorical_columns": categorical_columns,
            "datetime_like_columns": datetime_like_columns,
            "possible_id_columns": possible_id_columns,
            "constant_columns": constant_columns,
            "high_cardinality_columns": high_cardinality_columns,
            "numeric_like_columns": numeric_like_columns,
            "outlier_summary": outlier_summary,
        }
        profile["quality_score"] = self._quality_score(df, profile, total_cells)
        return profile

    def _detect_numeric_like_columns(self, df: pd.DataFrame) -> list[str]:
        columns = []
        for column in df.select_dtypes(include=["object", "string"]).columns:
            values = df[column].dropna().astype(str).str.strip()
            if values.empty:
                continue
            converted = pd.to_numeric(values.str.replace(",", "", regex=False), errors="coerce")
            if converted.notna().mean() >= 0.8:
                columns.append(column)
        return columns

    def _detect_datetime_like_columns(self, df: pd.DataFrame) -> list[str]:
        columns = []
        date_name_pattern = re.compile(r"(date|time|dob|created|updated|joined)", re.IGNORECASE)
        for column in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[column]):
                columns.append(column)
                continue
            if not date_name_pattern.search(str(column)):
                continue
            values = df[column].dropna()
            if values.empty:
                continue
            converted = pd.to_datetime(values, errors="coerce", format="mixed")
            if converted.notna().mean() >= 0.8:
                columns.append(column)
        return columns

    def _detect_possible_id_columns(self, df: pd.DataFrame) -> list[str]:
        id_columns = []
        for column in df.columns:
            name = str(column).lower()
            non_null = df[column].dropna()
            if non_null.empty:
                continue
            unique_ratio = non_null.nunique(dropna=True) / len(non_null)
            if name.endswith("id") or name.endswith("_id") or unique_ratio >= 0.95:
                id_columns.append(column)
        return id_columns

    def _detect_high_cardinality_columns(self, df: pd.DataFrame) -> list[str]:
        columns = []
        for column in df.select_dtypes(include=["object", "category", "string"]).columns:
            non_null = df[column].dropna()
            if len(non_null) >= 10 and non_null.nunique() / len(non_null) >= 0.8:
                columns.append(column)
        return columns

    def _outlier_summary(self, df: pd.DataFrame, numeric_columns: list[str]) -> dict[str, dict[str, float | int]]:
        summary = {}
        for column in numeric_columns:
            series = df[column].dropna()
            if series.empty:
                continue
            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1
            if iqr == 0:
                count = 0
                lower = float(q1)
                upper = float(q3)
            else:
                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr
                count = int(((series < lower) | (series > upper)).sum())
            summary[column] = {"outlier_count": count, "lower_bound": float(lower), "upper_bound": float(upper)}
        return summary

    def _quality_score(self, df: pd.DataFrame, profile: dict[str, Any], total_cells: int) -> int:
        score = 100.0
        missing_ratio = sum(profile["missing_values_by_column"].values()) / total_cells
        duplicate_ratio = profile["duplicate_rows_count"] / max(profile["row_count"], 1)
        empty_column_ratio = len(profile["empty_columns"]) / max(profile["column_count"], 1)
        outlier_count = sum(item["outlier_count"] for item in profile["outlier_summary"].values())
        numeric_cell_count = max(profile["row_count"] * max(len(profile["numeric_columns"]), 1), 1)
        outlier_ratio = outlier_count / numeric_cell_count
        messy_name_ratio = sum(1 for column in df.columns if self._is_messy_column_name(column)) / max(len(df.columns), 1)
        type_issue_ratio = (len(profile["numeric_like_columns"]) + len(profile["datetime_like_columns"])) / max(len(df.columns), 1)

        score -= min(25, missing_ratio * 100)
        score -= min(20, duplicate_ratio * 100)
        score -= min(15, empty_column_ratio * 30)
        score -= min(15, type_issue_ratio * 25)
        score -= min(15, outlier_ratio * 100)
        score -= min(10, messy_name_ratio * 20)
        return int(max(0, min(100, round(score))))

    def _is_messy_column_name(self, column: str) -> bool:
        text = str(column)
        return text != text.strip() or bool(re.search(r"[^a-zA-Z0-9_]", text)) or text != text.lower()
