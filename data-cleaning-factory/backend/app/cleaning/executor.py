from app.cleaning.registry import CLEANING_REGISTRY
from app.cleaning.rules import standardize_column_names


def execute_cleaning_plan(df, plan: list[dict]):
    cleaned = df.copy()
    log = []
    column_name_map = {}

    for item in plan:
        action = item.get("action")
        target_columns = _resolve_target_columns(item.get("target_columns", []), column_name_map, cleaned.columns)
        rows_before, columns_before = cleaned.shape

        try:
            function = CLEANING_REGISTRY.get(action)
            if function is None:
                raise ValueError(f"Unsupported cleaning action: {action}")

            if action in {
                "standardize_column_names",
                "strip_whitespace",
                "remove_duplicate_rows",
                "drop_empty_rows",
                "drop_empty_columns",
            }:
                cleaned = function(cleaned)
            else:
                cleaned = function(cleaned, target_columns)

            status = "success"
            message = "Applied successfully."
        except Exception as exc:
            status = "failed"
            message = str(exc)

        rows_after, columns_after = cleaned.shape
        log.append(
            {
                "action": action,
                "target_columns": target_columns,
                "rows_before": int(rows_before),
                "rows_after": int(rows_after),
                "columns_before": int(columns_before),
                "columns_after": int(columns_after),
                "status": status,
                "message": message,
            }
        )

        if action == "standardize_column_names" and status == "success":
            standardized_columns = standardize_column_names(df).columns.tolist()
            column_name_map = dict(zip(df.columns.tolist(), standardized_columns))

    return cleaned, log


def _resolve_target_columns(target_columns: list[str], column_name_map: dict[str, str], current_columns) -> list[str]:
    current = set(current_columns)
    resolved = []
    for column in target_columns:
        candidate = column_name_map.get(column, column)
        if candidate in current:
            resolved.append(candidate)
    return resolved
