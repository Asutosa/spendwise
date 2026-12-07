import os
import pandas as pd


def rule_based_insights(summary, findings):
    executive = (
        f"Spending totaled {summary['total']:,.2f} across {summary['transactions']} transactions. "
        f"The highest-spending department was {summary['department']}, with an overall budget utilization of "
        f"{summary['budget_utilization']:.1f}%."
    )
    key_findings = findings[:5]
    attention = findings[1:4] if len(findings) > 1 else ["No major budget or anomaly risks were identified in the current view."]
    recommendations = [
        "Review the largest department and category variances before the next reporting cycle.",
        "Validate potential anomalies with transaction owners and retain supporting documentation.",
        "Monitor areas near or above budget limits and confirm corrective actions.",
    ]
    return {"Executive Summary": executive, "Key Findings": key_findings,
            "Areas Requiring Attention": attention, "Recommendations": recommendations,
            "Source": "Rule-based analysis"}


def generate_insights(summary, aggregated, anomalies):
    total = summary["total"]
    top_dept = aggregated["department"].iloc[0] if not aggregated["department"].empty else None
    top_category = aggregated["category"].iloc[0] if not aggregated["category"].empty else None
    findings = []
    if top_dept is not None:
        amount = float(aggregated["department"]["Amount"].iloc[0])
        findings.append(f"{top_dept['Department']} is the highest-spending department at {amount:,.2f}, "
                        f"representing {amount / total * 100:.1f}% of current spending." if total else
                        "No spending was recorded in the current view.")
    if top_category is not None:
        amount = float(aggregated["category"]["Amount"].iloc[0])
        findings.append(f"{top_category['Category']} is the largest category at {amount:,.2f}.")
    if len(aggregated["monthly"]) >= 2:
        recent = aggregated["monthly"].tail(2)
        change = (recent["Amount"].iloc[-1] / recent["Amount"].iloc[-2] - 1) * 100 if recent["Amount"].iloc[-2] else 0
        findings.append(f"Spending changed by {change:.1f}% between the latest two available months.")
    over = aggregated["budget"]
    if over is not None and not over.empty:
        over_count = int((over["Status"] == "Over budget").sum())
        near_count = int((over["Status"] == "Near limit").sum())
        if over_count:
            findings.append(f"{over_count} department/category budgets are over 100% utilized.")
        if near_count:
            findings.append(f"{near_count} department/category budgets are between 80% and 100% utilized.")
    findings.append(f"{len(anomalies)} transactions are flagged for manual review.")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return rule_based_insights(summary, findings)
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = (
            "Create a concise management expense report with exactly these sections: Executive Summary, "
            "Key Findings, Areas Requiring Attention, Recommendations. Use only the following calculated facts "
            "and clearly label recommendations separately. Do not invent numbers or accuse fraud. "
            f"Facts: {summary}; Findings: {findings}; Budget risks: "
            f"{aggregated['budget'][['Department','Category','Utilization %','Status']].head(10).to_dict('records') if not aggregated['budget'].empty else []}"
        )
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        text = response.choices[0].message.content
        return {"Generated Report": text, "Source": "OpenAI"}
    except Exception as exc:
        fallback = rule_based_insights(summary, findings)
        fallback["API Error"] = f"AI generation failed: {str(exc)}"
        fallback["Source"] = "Rule-based fallback"
        return fallback
