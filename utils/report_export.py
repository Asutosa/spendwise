from io import BytesIO
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.utils import get_column_letter


def style_sheet(ws, title, headers=None):
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A4"
    ws["A1"] = title
    ws["A1"].font = Font(bold=True, size=16, color="FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor="17324D")
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(len(headers or []), 1))
    ws["A2"] = "SpendWise management report"
    ws["A2"].font = Font(color="64748B", italic=True)
    if headers:
        for i, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=i, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="2C7A7B")
            cell.alignment = Alignment(horizontal="center")


def auto_width(ws):
    for column in ws.columns:
        letter = get_column_letter(column[0].column)
        width = max(len(str(cell.value)) if cell.value is not None else 0 for cell in column)
        ws.column_dimensions[letter].width = min(max(width + 2, 12), 42)


def write_dataframe(ws, df, start_row=4):
    for r, values in enumerate(df.itertuples(index=False, name=None), start=start_row):
        for c, value in enumerate(values, 1):
            ws.cell(r, c, value)


def build_excel_report(filtered, monthly, departments, categories, budgets, anomalies, summary):
    output = BytesIO()
    wb = Workbook()
    wb.remove(wb.active)

    ws = wb.create_sheet("Executive Summary")
    style_sheet(ws, "Executive Summary", [])
    ws.freeze_panes = "A4"
    rows = [
        ("Metric", "Value"),
        ("Total Expenses", summary["total"]),
        ("Monthly Average", summary["monthly"]),
        ("Highest Spending Department", summary["department"]),
        ("Transactions", summary["transactions"]),
        ("Budget Utilization", summary["budget_utilization"] / 100),
    ]
    for r, (label, value) in enumerate(rows, 3):
        ws.cell(r, 1, label)
        ws.cell(r, 2, value)
        if r == 3:
            ws.cell(r, 1).font = Font(bold=True, color="FFFFFF")
            ws.cell(r, 2).font = Font(bold=True, color="FFFFFF")
            ws.cell(r, 1).fill = PatternFill("solid", fgColor="2C7A7B")
            ws.cell(r, 2).fill = PatternFill("solid", fgColor="2C7A7B")
    ws["B4"].number_format = '#,##0.00'
    ws["B5"].number_format = '#,##0.00'
    ws["B7"].number_format = '0.0%'
    auto_width(ws)

    sheets = [
        ("Monthly Trends", monthly),
        ("Department Analysis", departments),
        ("Category Analysis", categories),
        ("Budget Comparison", budgets),
        ("Anomaly Report", anomalies),
        ("Cleaned Transactions", filtered),
    ]
    for name, df in sheets:
        ws = wb.create_sheet(name)
        df = df.copy() if df is not None else pd.DataFrame()
        headers = list(df.columns)
        style_sheet(ws, name, headers)
        write_dataframe(ws, df)
        ws.auto_filter.ref = f"A3:{get_column_letter(max(len(headers), 1))}{max(len(df) + 3, 3)}"
        for row in ws.iter_rows(min_row=4, max_row=max(len(df) + 3, 4), min_col=1, max_col=max(len(headers), 1)):
            for cell in row:
                if isinstance(cell.value, float):
                    cell.number_format = '#,##0.00'
        if name == "Budget Comparison" and "Status" in df.columns:
            status_col = df.columns.get_loc("Status") + 1
            letter = get_column_letter(status_col)
            ws.conditional_formatting.add(
                f"{letter}4:{letter}{len(df)+3}",
                CellIsRule(operator="equal", formula=['"Over budget"'],
                           fill=PatternFill("solid", fgColor="FEE2E2")))
        auto_width(ws)

    wb.save(output)
    return output.getvalue()
