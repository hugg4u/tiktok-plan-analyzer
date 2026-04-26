"""
Google Sheets MCP Server (MCP #3)
==================================
Read and write data to Google Sheets using gspread.
Dynamically reads sheet structure so user can use any column layout.

Tools:
- create_or_open_spreadsheet: Create/open spreadsheet and setup headers
- read_sheet_structure: Read existing column headers from a sheet
- read_sheet: Read all data
- append_rows: Add new rows
- update_row: Update a specific row
- get_sheet_stats: Get statistics
- list_spreadsheets: List available spreadsheets
"""

import json
import os
from typing import Optional
from datetime import datetime

from fastmcp import FastMCP
import gspread
from google.oauth2.service_account import Credentials

mcp = FastMCP("GoogleSheetsServer")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

_gc: Optional[gspread.Client] = None


def _get_client() -> gspread.Client:
    """Get or create authenticated gspread client."""
    global _gc
    if _gc is None:
        creds_path = os.getenv(
            "GOOGLE_CREDENTIALS_PATH",
            "./credentials/service_account.json",
        )
        credentials = Credentials.from_service_account_file(creds_path, scopes=SCOPES)
        _gc = gspread.authorize(credentials)
    return _gc


@mcp.tool()
async def list_spreadsheets() -> str:
    """List all Google Spreadsheets accessible by the service account.

    Returns:
        JSON array of spreadsheet names and URLs.
    """
    gc = _get_client()
    sheets = gc.openall()
    result = [{"name": s.title, "url": s.url, "id": s.id} for s in sheets]
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool()
async def read_sheet_structure(
    spreadsheet_name: str,
    sheet_name: Optional[str] = None,
) -> str:
    """Read the column headers and sheet tabs from an existing spreadsheet.
    Use this to understand the structure before writing data.

    Args:
        spreadsheet_name: Name of the spreadsheet.
        sheet_name: Optional specific tab name. If None, returns all tabs.

    Returns:
        JSON with sheet tabs and their column headers.
    """
    gc = _get_client()

    try:
        sh = gc.open(spreadsheet_name)
    except gspread.SpreadsheetNotFound:
        return json.dumps({"error": f"Spreadsheet '{spreadsheet_name}' not found"})

    result = {"spreadsheet": spreadsheet_name, "url": sh.url, "tabs": []}

    worksheets = [sh.worksheet(sheet_name)] if sheet_name else sh.worksheets()

    for ws in worksheets:
        headers = ws.row_values(1) if ws.row_count > 0 else []
        row_count = len(ws.get_all_values()) - 1 if headers else 0
        result["tabs"].append({
            "name": ws.title,
            "headers": headers,
            "row_count": max(0, row_count),
        })

    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool()
async def create_or_open_spreadsheet(
    spreadsheet_name: str,
    sheet_name: str = "Sheet1",
    headers_json: str = "[]",
) -> str:
    """Create a new spreadsheet or open existing. Optionally set headers.

    Args:
        spreadsheet_name: Name of the spreadsheet.
        sheet_name: Tab name (default "Sheet1").
        headers_json: JSON array of header strings. If empty, no headers set.

    Returns:
        Spreadsheet URL and status.
    """
    gc = _get_client()

    try:
        sh = gc.open(spreadsheet_name)
        status = "opened existing"
    except gspread.SpreadsheetNotFound:
        sh = gc.create(spreadsheet_name)
        status = "created new"

    try:
        ws = sh.worksheet(sheet_name)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=sheet_name, rows=1000, cols=26)

    # Set headers if provided and sheet is empty
    try:
        headers = json.loads(headers_json)
    except json.JSONDecodeError:
        headers = []

    existing = ws.get_all_values()
    if headers and not existing:
        ws.append_row(headers)

    return json.dumps({
        "status": status,
        "spreadsheet": spreadsheet_name,
        "sheet": sheet_name,
        "url": sh.url,
        "headers": headers or (existing[0] if existing else []),
    }, ensure_ascii=False, indent=2)


@mcp.tool()
async def read_sheet(
    spreadsheet_name: str,
    sheet_name: str = "Sheet1",
) -> str:
    """Read all data from a worksheet.

    Args:
        spreadsheet_name: Name of the spreadsheet.
        sheet_name: Tab name.

    Returns:
        JSON array of rows as dicts (keyed by headers).
    """
    gc = _get_client()

    try:
        sh = gc.open(spreadsheet_name)
        ws = sh.worksheet(sheet_name)
    except (gspread.SpreadsheetNotFound, gspread.WorksheetNotFound) as e:
        return json.dumps({"error": str(e)})

    records = ws.get_all_records()
    return json.dumps(records, ensure_ascii=False, indent=2)


@mcp.tool()
async def append_rows(
    spreadsheet_name: str,
    rows_json: str,
    sheet_name: str = "Sheet1",
) -> str:
    """Append rows of data to a Google Sheet.
    Automatically maps data keys to existing column headers.

    Args:
        spreadsheet_name: Name of the spreadsheet.
        rows_json: JSON array of objects. Keys should match column headers.
        sheet_name: Tab name.

    Returns:
        Number of rows added.
    """
    gc = _get_client()

    try:
        sh = gc.open(spreadsheet_name)
        ws = sh.worksheet(sheet_name)
    except (gspread.SpreadsheetNotFound, gspread.WorksheetNotFound) as e:
        return json.dumps({"error": str(e)})

    try:
        rows = json.loads(rows_json)
    except json.JSONDecodeError:
        return json.dumps({"error": "Invalid JSON"})

    if not isinstance(rows, list):
        rows = [rows]

    # Get existing headers
    headers = ws.row_values(1)
    if not headers:
        return json.dumps({"error": "Sheet has no headers. Set headers first."})

    added = 0
    for row_data in rows:
        # Map row data to header columns
        row_values = []
        for header in headers:
            # Try exact match first, then case-insensitive, then key variations
            value = row_data.get(header, "")
            if not value:
                # Try lowercase/underscore variations
                key_variations = [
                    header.lower(),
                    header.lower().replace(" ", "_"),
                    header.replace(" ", "_"),
                ]
                for key in key_variations:
                    if key in row_data:
                        value = row_data[key]
                        break
            row_values.append(str(value) if value else "")

        ws.append_row(row_values, value_input_option="USER_ENTERED")
        added += 1

    return json.dumps({
        "status": "success",
        "rows_added": added,
        "sheet": sheet_name,
    }, ensure_ascii=False)


@mcp.tool()
async def update_row(
    spreadsheet_name: str,
    row_number: int,
    updates_json: str,
    sheet_name: str = "Sheet1",
) -> str:
    """Update specific cells in a row.

    Args:
        spreadsheet_name: Name of the spreadsheet.
        row_number: Row number (1-indexed, header is row 1).
        updates_json: JSON object mapping column names to new values.
        sheet_name: Tab name.

    Returns:
        Status of update.
    """
    gc = _get_client()

    try:
        sh = gc.open(spreadsheet_name)
        ws = sh.worksheet(sheet_name)
    except (gspread.SpreadsheetNotFound, gspread.WorksheetNotFound) as e:
        return json.dumps({"error": str(e)})

    try:
        updates = json.loads(updates_json)
    except json.JSONDecodeError:
        return json.dumps({"error": "Invalid JSON"})

    headers = ws.row_values(1)
    updated = 0
    for col_name, value in updates.items():
        if col_name in headers:
            col_idx = headers.index(col_name) + 1
            ws.update_cell(row_number, col_idx, value)
            updated += 1

    return json.dumps({
        "status": "success",
        "row": row_number,
        "fields_updated": updated,
    })


@mcp.tool()
async def get_sheet_stats(
    spreadsheet_name: str,
    sheet_name: str = "Sheet1",
) -> str:
    """Get statistics about a Google Sheet.

    Args:
        spreadsheet_name: Name of the spreadsheet.
        sheet_name: Tab name.

    Returns:
        Stats including row count, headers, and last entry.
    """
    gc = _get_client()

    try:
        sh = gc.open(spreadsheet_name)
        ws = sh.worksheet(sheet_name)
    except (gspread.SpreadsheetNotFound, gspread.WorksheetNotFound) as e:
        return json.dumps({"error": str(e)})

    all_values = ws.get_all_values()
    headers = all_values[0] if all_values else []
    total_rows = len(all_values) - 1 if all_values else 0

    return json.dumps({
        "spreadsheet": spreadsheet_name,
        "sheet": sheet_name,
        "url": sh.url,
        "headers": headers,
        "total_rows": total_rows,
        "last_row": all_values[-1] if total_rows > 0 else [],
    }, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run()
