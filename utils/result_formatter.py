from typing import Any


def result_formatter(headers: list[str], rows: list[dict[str, Any]]) -> None:

    if not headers:
        return

    if not rows:
        # Print just headers if no rows
        print("  ".join(headers))
        return

    # Build columns by extracting values in header order
    # Each column is a list of values for that header
    columns: list[list[str]] = []
    for header in headers:
        column_values = [header]  # Start with header itself
        for row in rows:
            # Get value for this header, default to empty string if missing
            value = row.get(header, "")
            column_values.append(str(value))
        columns.append(column_values)

    # Calculate max width for each column
    col_widths: list[int] = [max(len(cell) for cell in col) for col in columns]

    def format_row(row_values: list[str]) -> str:
        parts: list[str] = []
        for i, cell in enumerate(row_values):
            text: str = str(cell)
            padding: int = col_widths[i] - len(text)
            parts.append(text + " " * padding)
        return "  ".join(parts)

    # Print header row
    print(format_row(headers))

    # Print data rows
    for row in rows:
        row_values = [str(row.get(header, "")) for header in headers]
        print(format_row(row_values))
