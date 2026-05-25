import re

import pandas as pd


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    columns = []
    seen = {}
    for column in cleaned.columns:
        name = str(column).strip().lower()
        name = re.sub(r"[^a-z0-9]+", "_", name)
        name = re.sub(r"_+", "_", name).strip("_") or "column"
        count = seen.get(name, 0)
        seen[name] = count + 1
        columns.append(name if count == 0 else f"{name}_{count + 1}")
    cleaned.columns = columns
    return cleaned


def strip_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    for column in cleaned.select_dtypes(include=["object", "string"]).columns:
        cleaned[column] = cleaned[column].map(lambda value: value.strip() if isinstance(value, str) else value)
    return cleaned


def remove_duplicate_rows(df: pd.DataFrame) -> pd.DataFrame:
    return df.drop_duplicates().reset_index(drop=True)


def drop_empty_rows(df: pd.DataFrame) -> pd.DataFrame:
    return df.dropna(how="all").reset_index(drop=True)


def drop_empty_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.dropna(axis=1, how="all")


def convert_numeric_like_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    cleaned = df.copy()
    for column in columns:
        if column not in cleaned.columns:
            continue
        values = cleaned[column].dropna().astype(str).str.replace(",", "", regex=False).str.strip()
        if values.empty:
            continue
        converted = pd.to_numeric(values, errors="coerce")
        if converted.notna().mean() >= 0.8:
            cleaned[column] = pd.to_numeric(
                cleaned[column].astype(str).str.replace(",", "", regex=False).str.strip(),
                errors="coerce",
            )
    return cleaned


def convert_datetime_like_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    cleaned = df.copy()
    for column in columns:
        if column not in cleaned.columns:
            continue
        values = cleaned[column].dropna()
        if values.empty:
            continue
        converted = pd.to_datetime(values, errors="coerce", format="mixed")
        if converted.notna().mean() >= 0.8:
            cleaned[column] = pd.to_datetime(cleaned[column], errors="coerce", format="mixed")
    return cleaned


def fill_missing_numeric_with_median(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    cleaned = df.copy()
    for column in columns:
        if column in cleaned.columns and pd.api.types.is_numeric_dtype(cleaned[column]):
            median = cleaned[column].median()
            cleaned[column] = cleaned[column].fillna(median)
    return cleaned


def fill_missing_categorical_with_mode(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    cleaned = df.copy()
    for column in columns:
        if column not in cleaned.columns:
            continue
        mode = cleaned[column].mode(dropna=True)
        fill_value = mode.iloc[0] if not mode.empty else "unknown"
        cleaned[column] = cleaned[column].fillna(fill_value)
    return cleaned


def normalize_categorical_text(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    cleaned = df.copy()
    for column in columns:
        if column not in cleaned.columns:
            continue
        if pd.api.types.is_object_dtype(cleaned[column]) or pd.api.types.is_string_dtype(cleaned[column]):
            cleaned[column] = cleaned[column].map(
                lambda value: re.sub(r"\s+", " ", value.strip().lower()) if isinstance(value, str) else value
            )
    return cleaned


def cap_numeric_outliers_iqr(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    cleaned = df.copy()
    for column in columns:
        if column not in cleaned.columns or not pd.api.types.is_numeric_dtype(cleaned[column]):
            continue
        series = cleaned[column].dropna()
        if series.empty:
            continue
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        cleaned[column] = cleaned[column].clip(lower=lower, upper=upper)
    return cleaned
