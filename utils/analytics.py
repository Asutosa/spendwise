import pandas as pd
import numpy as np


def filter_expenses(df, start_date=None, end_date=None, departments=None, categories=None):
    filtered = df.copy()
    if not filtered.empty:
        if start_date:
            filtered = filtered[filtered["Date"] >= pd.Timestamp(start_date)]
        if end_date:
            filtered = filtered[filtered["Date"] <= pd.Timestamp(end_date)]
        if departments:
            filtered = filtered[filtered["Department"].isin(departments)]
        if categories:
            filtered = filtered[filtered["Category"].isin(categories)]
    return filtered


def kpis(df, budgets=None):
    if df.empty:
        return {"total": 0.0, "monthly": 0.0, "department": "No data",
                "transactions": 0, "budget_utilization": 0.0}
    total = float(df["Amount"].sum())
    months = df["Date"].dt.to_period("M").nunique()
    dept = df.groupby("Department")["Amount"].sum().sort_values(ascending=False)
    allocation = float(budgets["Allocated Budget"].sum()) if budgets is not None and not budgets.empty else 0.0
    utilization = total / allocation * 100 if allocation else 0.0
    return {"total": total, "monthly": total / max(months, 1),
            "department": dept.index[0] if not dept.empty else "No data",
            "transactions": len(df), "budget_utilization": utilization}


def monthly_trends(df):
    if df.empty:
        return pd.DataFrame(columns=["Month", "Amount"])
    result = df.groupby(df["Date"].dt.to_period("M"))["Amount"].sum().reset_index()
    result["Month"] = result["Date"].astype(str)
    return result.rename(columns={"Amount": "Amount"})[["Month", "Amount"]]


def department_summary(df):
    if df.empty:
        return pd.DataFrame(columns=["Department", "Amount"])
    return df.groupby("Department", as_index=False)["Amount"].sum().sort_values("Amount", ascending=False)


def category_summary(df):
    if df.empty:
        return pd.DataFrame(columns=["Category", "Amount"])
    return df.groupby("Category", as_index=False)["Amount"].sum().sort_values("Amount", ascending=False)


def vendor_summary(df, limit=10):
    if df.empty:
        return pd.DataFrame(columns=["Vendor", "Amount"])
    return df.groupby("Vendor", as_index=False)["Amount"].sum().sort_values("Amount", ascending=False).head(limit)
