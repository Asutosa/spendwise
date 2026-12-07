import pandas as pd


def budget_status(utilization):
    if utilization > 100:
        return "Over budget"
    if utilization >= 80:
        return "Near limit"
    return "Within budget"


def analyze_budgets(expenses, budgets, respect_filters=True):
    if budgets is None or budgets.empty:
        return pd.DataFrame(columns=["Department", "Category", "Allocated Budget", "Actual Spending",
                                     "Remaining Budget", "Utilization %", "Status"])
    actual = expenses.groupby(["Department", "Category"], as_index=False)["Amount"].sum()
    actual = actual.rename(columns={"Amount": "Actual Spending"})
    comparison = budgets.merge(actual, on=["Department", "Category"], how="left")
    comparison["Actual Spending"] = comparison["Actual Spending"].fillna(0)
    comparison["Remaining Budget"] = comparison["Allocated Budget"] - comparison["Actual Spending"]
    comparison["Utilization %"] = (comparison["Actual Spending"] / comparison["Allocated Budget"].replace(0, 1) * 100).round(1)
    comparison["Status"] = comparison["Utilization %"].apply(budget_status)
    comparison = comparison.rename(columns={"Allocated Budget": "Allocated Budget"})
    return comparison.sort_values("Utilization %", ascending=False)
