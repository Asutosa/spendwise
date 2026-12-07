import pandas as pd
import numpy as np


REQUIRED_COLUMNS = ["Date", "Department", "Category", "Description", "Vendor", "Amount"]
ALIASES = {
    "transaction date": "Date", "expense date": "Date",
    "dept": "Department", "department name": "Department",
    "expense category": "Category", "expense": "Amount", "cost": "Amount",
    "supplier": "Vendor", "payment": "Payment Method",
}


def normalize_columns(df):
    mapping = {}
    for column in df.columns:
        clean = str(column).strip().lower()
        clean = " ".join(clean.replace("_", " ").replace("-", " ").split())
        mapping[column] = ALIASES.get(clean, " ".join(word.capitalize() for word in clean.split()))
    result = df.rename(columns=mapping)
    if "Date" not in result.columns and "date" in [str(c).lower() for c in result.columns]:
        result = result.rename(columns={next(c for c in result.columns if str(c).lower() == "date"): "Date"})
    return result


def clean_expenses(df):
    original_rows = len(df)
    work = normalize_columns(df.copy())
    missing = [column for column in REQUIRED_COLUMNS if column not in work.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    work["Date"] = pd.to_datetime(work["Date"], errors="coerce")
    work["Amount"] = pd.to_numeric(work["Amount"], errors="coerce")
    for column in ["Department", "Category", "Description", "Vendor", "Payment Method", "Status"]:
        if column not in work.columns:
            work[column] = "Unknown" if column in ["Department", "Category", "Description", "Vendor"] else "Not Provided"
        work[column] = work[column].astype("string").str.strip().replace("", pd.NA).fillna("Unknown")

    valid = work["Date"].notna() & work["Amount"].notna() & (work["Amount"] >= 0)
    cleaned = work.loc[valid].copy()
    cleaned["Department"] = cleaned["Department"].str.replace(r"\s+", " ", regex=True).str.title()
    cleaned["Category"] = cleaned["Category"].str.replace(r"\s+", " ", regex=True).str.title()
    cleaned["Payment Method"] = cleaned["Payment Method"].fillna("Unknown")
    cleaned["Status"] = cleaned["Status"].fillna("Unknown")

    excluded = original_rows - len(cleaned)
    flagged = int((work["Amount"].isna() | work["Date"].isna()).sum()) if len(work) else 0
    return cleaned.sort_values("Date"), {
        "imported": original_rows,
        "cleaned": len(cleaned),
        "excluded": excluded,
        "flagged": flagged,
    }
