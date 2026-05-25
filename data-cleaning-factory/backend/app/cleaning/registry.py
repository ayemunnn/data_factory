from app.cleaning.rules import (
    cap_numeric_outliers_iqr,
    convert_datetime_like_columns,
    convert_numeric_like_columns,
    drop_empty_columns,
    drop_empty_rows,
    fill_missing_categorical_with_mode,
    fill_missing_numeric_with_median,
    normalize_categorical_text,
    remove_duplicate_rows,
    standardize_column_names,
    strip_whitespace,
)

CLEANING_REGISTRY = {
    "standardize_column_names": standardize_column_names,
    "strip_whitespace": strip_whitespace,
    "remove_duplicate_rows": remove_duplicate_rows,
    "drop_empty_rows": drop_empty_rows,
    "drop_empty_columns": drop_empty_columns,
    "convert_numeric_like_columns": convert_numeric_like_columns,
    "convert_datetime_like_columns": convert_datetime_like_columns,
    "fill_missing_numeric_with_median": fill_missing_numeric_with_median,
    "fill_missing_categorical_with_mode": fill_missing_categorical_with_mode,
    "normalize_categorical_text": normalize_categorical_text,
    "cap_numeric_outliers_iqr": cap_numeric_outliers_iqr,
}
