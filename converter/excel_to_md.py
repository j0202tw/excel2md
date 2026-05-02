from datetime import datetime

import pandas as pd


def read_excel(filepath: str) -> dict[str, pd.DataFrame]:
    """Read all sheets from an Excel file into a dict of DataFrames."""
    xls = pd.ExcelFile(filepath, engine=None)
    sheets = {}
    for name in xls.sheet_names:
        df = xls.parse(name, header=None)
        df = df.convert_dtypes()
        sheets[name] = df
    return sheets


def _format_value(val) -> str:
    """Format a single cell value for markdown output."""
    if pd.isna(val):
        return ""
    if isinstance(val, float) and val == val and val == int(val):
        return str(int(val))
    return str(val)


def df_to_markdown(df: pd.DataFrame, sheet_name: str, include_timestamp: bool = True) -> str:
    """Convert a DataFrame to a Markdown table string."""
    lines = []
    lines.append(f"# {sheet_name}")
    lines.append("")

    if include_timestamp:
        lines.append(f"> *Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        lines.append("")

    if df.empty:
        lines.append("*Empty sheet*")
        lines.append("")
        return "\n".join(lines)

    rows = df.values.tolist()
    headers = [_format_value(v) for v in rows[0]]
    data = [[_format_value(v) for v in row] for row in rows[1:]]

    header = "| " + " | ".join(headers) + " |"
    separator = "| " + " | ".join("---" for _ in headers) + " |"

    lines.append(header)
    lines.append(separator)
    for row in data:
        lines.append("| " + " | ".join(row) + " |")

    lines.append("")
    lines.append(f"*Rows: {len(data)} | Columns: {len(headers)}*")
    lines.append("")

    return "\n".join(lines)


def convert_file(filepath: str) -> dict[str, str]:
    """Convert all sheets in an Excel file to Markdown strings.

    Returns a dict mapping sheet_name -> markdown string.
    """
    sheets = read_excel(filepath)
    result = {}
    for name, df in sheets.items():
        result[name] = df_to_markdown(df, name)

    main_md = ""
    for i, (name, md) in enumerate(result.items()):
        if i > 0:
            main_md += "\n---\n\n"
        main_md += md

    result["__combined__"] = main_md
    return result
