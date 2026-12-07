import pandas as pd


def detect_anomalies(df, threshold=5000):
    if df.empty:
        return pd.DataFrame(columns=["Date", "Department", "Category", "Vendor", "Description", "Amount", "Reason"])
    work = df.copy()
    category_mean = work.groupby("Category")["Amount"].transform("mean")
    duplicate = work.duplicated(subset=["Date", "Amount", "Vendor", "Description"], keep=False)
    reasons = []
    category_avg_reason = (work["Amount"] > category_mean * 2.5)
    threshold_reason = work["Amount"] > threshold
    dept_mean = work.groupby("Department")["Amount"].transform("mean")
    dept_reason = work["Amount"] > dept_mean * 2.5

    for i in range(len(work)):
        flags = []
        if duplicate.iloc[i]:
            flags.append("Duplicate transaction pattern")
        if category_avg_reason.iloc[i]:
            flags.append("Amount is over 2.5 times the category average")
        if threshold_reason.iloc[i]:
            flags.append(f"Amount exceeds configured threshold of {threshold:,.2f}")
        if dept_reason.iloc[i]:
            flags.append("Amount is over 2.5 times the department average")
        reasons.append("; ".join(flags))

    work["Reason"] = reasons
    anomalous = work[work["Reason"] != ""].copy()
    return anomalous[["Date", "Department", "Category", "Vendor", "Description", "Amount", "Reason"]]
