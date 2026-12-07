import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dotenv import load_dotenv

from utils.data_generator import generate_sample_expenses, generate_budgets
from utils.data_processing import clean_expenses
from utils.analytics import filter_expenses, kpis, monthly_trends, department_summary, category_summary, vendor_summary
from utils.budget_analysis import analyze_budgets
from utils.anomaly_detection import detect_anomalies
from utils.ai_insights import generate_insights
from utils.report_export import build_excel_report

load_dotenv()

st.set_page_config(page_title="SpendWise", page_icon="SW", layout="wide")

CUSTOM_CSS = """
<style>
.stApp { background: #f6f8fb; }
section[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #e6ebf2; }
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding-top: 1.2rem; }
.block-container { padding-top: 1.7rem; max-width: 1450px; }
h1, h2, h3, p, label, span { color: #172033; }
h1 { font-size: 28px !important; margin-bottom: 0.2rem; }
.header-subtitle { color: #6b7280; margin-bottom: 1.2rem; }
.kpi-card { background: #fff; border: 1px solid #e7ecf2; border-radius: 14px;
    padding: 18px 20px; min-height: 118px; box-shadow: 0 4px 14px rgba(23,32,51,.025); }
.kpi-label { color: #758195; font-size: 13px; font-weight: 600; }
.kpi-value { color: #172033; font-size: 25px; font-weight: 750; margin-top: 7px; }
.chart-card { background: #fff; border: 1px solid #e7ecf2; border-radius: 14px;
    padding: 12px 12px 4px 12px; }
.status-card { border-left: 4px solid #2c7a7b; background: #fff; border-radius: 10px;
    padding: 12px 15px; border-top: 1px solid #edf0f4; border-right: 1px solid #edf0f4; border-bottom: 1px solid #edf0f4; }
div[data-testid="stMetric"] { background: #fff; border: 1px solid #e7ecf2; border-radius: 14px;
    padding: 16px; box-shadow: 0 4px 14px rgba(23,32,51,.025); }
.stButton>button { border-radius: 8px; border: 1px solid #dce3ec; }
.stDownloadButton>button { border-radius: 8px; background: #2c7a7b; color: white; border: 0; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

if "cleaned_data" not in st.session_state:
    st.session_state.cleaned_data = generate_sample_expenses()
if "cleaning_summary" not in st.session_state:
    st.session_state.cleaning_summary = {"imported": 422, "cleaned": 422, "excluded": 0, "flagged": 0}

with st.sidebar:
    st.markdown("## SpendWise")
    st.caption("Expense & management reporting")
    st.divider()
    page = st.radio("Navigation", [
        "Overview", "Expense Analysis", "Budget Monitoring", "AI Insights", "Reports & Export"
    ], label_visibility="collapsed")
    st.divider()
    data_mode = st.radio("Data source", ["Sample data", "Upload Excel"], horizontal=True)
    uploaded = None
    if data_mode == "Upload Excel":
        uploaded = st.file_uploader("Upload expenses (.xlsx)", type=["xlsx"])
        if uploaded is not None:
            try:
                raw = pd.read_excel(uploaded)
                cleaned, summary = clean_expenses(raw)
                st.session_state.cleaned_data = cleaned
                st.session_state.cleaning_summary = summary
                st.success(f"{summary['cleaned']} rows loaded")
                if summary["excluded"]:
                    st.warning(f"{summary['excluded']} rows excluded")
            except Exception as exc:
                st.error(str(exc))
    else:
        if "sample_selected" not in st.session_state:
            st.session_state.sample_selected = True

expenses = st.session_state.cleaned_data
budgets = generate_budgets()

if not expenses.empty:
    min_date = expenses["Date"].min().date()
    max_date = expenses["Date"].max().date()
else:
    min_date = max_date = pd.Timestamp.today().date()

st.markdown("### SpendWise — Expense & Management Reporting")
period_text = f"{min_date.strftime('%d %b %Y')} – {max_date.strftime('%d %b %Y')}"
st.markdown(f"<div class='header-subtitle'>Current period: <b>{period_text}</b></div>", unsafe_allow_html=True)

with st.container():
    filter_col1, filter_col2, filter_col3 = st.columns([1.4, 1, 1])
    with filter_col1:
        date_range = st.date_input("Date range", (min_date, max_date),
                                   min_value=min_date, max_value=max_date)
    departments = sorted(expenses["Department"].dropna().unique().tolist()) if not expenses.empty else []
    categories = sorted(expenses["Category"].dropna().unique().tolist()) if not expenses.empty else []
    with filter_col2:
        dept_filter = st.multiselect("Department", departments)
    with filter_col3:
        cat_filter = st.multiselect("Category", categories)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered = filter_expenses(expenses, start_date, end_date,
                           dept_filter or None, cat_filter or None)
summary = kpis(filtered, budgets)
budget_compare = analyze_budgets(filtered, budgets)
monthly = monthly_trends(filtered)
departments_table = department_summary(filtered)
categories_table = category_summary(filtered)
vendors_table = vendor_summary(filtered)

threshold = st.sidebar.number_input("Anomaly amount threshold", min_value=100.0, value=5000.0, step=500.0)
anomalies = detect_anomalies(filtered, threshold)


def kpi_card(label, value):
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
                f'<div class="kpi-value">{value}</div></div>', unsafe_allow_html=True)


def empty_chart(message="No data is available for the selected filters."):
    st.info(message)


if page == "Overview":
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi_card("Total expenses", f"${summary['total']:,.0f}")
    with c2:
        kpi_card("Monthly average", f"${summary['monthly']:,.0f}")
    with c3:
        kpi_card("Highest-spending department", summary["department"])
    with c4:
        kpi_card("Transactions", f"{summary['transactions']:,}")
    with c5:
        kpi_card("Budget utilization", f"{summary['budget_utilization']:.1f}%")

    st.write("")
    left, right = st.columns([1.45, 1])
    with left:
        st.subheader("Monthly spending trend")
        if monthly.empty:
            empty_chart()
        else:
            fig = px.area(monthly, x="Month", y="Amount", markers=True)
            fig.update_traces(line_color="#2C7A7B", fillcolor="rgba(44,122,123,.12)")
            fig.update_layout(height=330, margin=dict(l=10,r=10,t=20,b=10),
                              xaxis_title=None, yaxis_title="Spend", hovermode="x")
            st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Spending by department")
        if departments_table.empty:
            empty_chart()
        else:
            fig = px.bar(departments_table, x="Amount", y="Department", orientation="h",
                         color_discrete_sequence=["#4F72C4"])
            fig.update_layout(height=330, margin=dict(l=10,r=10,t=20,b=10),
                              yaxis={"categoryorder": "total ascending"}, xaxis_title="Spend")
            st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        st.subheader("Spending by category")
        if categories_table.empty:
            empty_chart()
        else:
            fig = px.pie(categories_table, names="Category", values="Amount", hole=.58,
                         color_discrete_sequence=px.colors.sequential.Teal)
            fig.update_layout(height=330, margin=dict(l=10,r=10,t=20,b=10), showlegend=True)
            st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Budget vs actual")
        if budget_compare.empty:
            empty_chart()
        else:
            top_budget = budget_compare.head(12)
            fig = go.Figure()
            fig.add_bar(y=top_budget["Category"], x=top_budget["Allocated Budget"], name="Budget",
                        orientation="h", marker_color="#CBD5E1")
            fig.add_bar(y=top_budget["Category"], x=top_budget["Actual Spending"], name="Actual",
                        orientation="h", marker_color="#2C7A7B")
            fig.update_layout(barmode="group", height=330, margin=dict(l=10,r=10,t=20,b=10),
                              xaxis_title="Amount")
            st.plotly_chart(fig, use_container_width=True)

elif page == "Expense Analysis":
    st.subheader("Expense Analysis")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Average transaction", f"${filtered['Amount'].mean():,.2f}" if not filtered.empty else "$0")
    c2.metric("Highest category",
              categories_table.iloc[0]["Category"] if not categories_table.empty else "No data")
    c3.metric("Lowest category",
              categories_table.iloc[-1]["Category"] if not categories_table.empty else "No data")
    c4.metric("Top vendor",
              vendors_table.iloc[0]["Vendor"] if not vendors_table.empty else "No data")

    left, right = st.columns(2)
    with left:
        st.subheader("Department breakdown")
        if departments_table.empty:
            empty_chart()
        else:
            fig = px.bar(departments_table, x="Department", y="Amount", color_discrete_sequence=["#4F72C4"])
            fig.update_layout(height=340, margin=dict(l=10,r=10,t=20,b=10))
            st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Category breakdown")
        if categories_table.empty:
            empty_chart()
        else:
            fig = px.bar(categories_table, x="Category", y="Amount", color_discrete_sequence=["#2C7A7B"])
            fig.update_layout(height=340, margin=dict(l=10,r=10,t=20,b=10))
            st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top vendors")
    if vendors_table.empty:
        empty_chart()
    else:
        fig = px.bar(vendors_table, x="Vendor", y="Amount", color_discrete_sequence=["#7C6FBE"])
        fig.update_layout(height=300, margin=dict(l=10,r=10,t=20,b=10), xaxis_tickangle=-25)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Transactions")
    search = st.text_input("Search description or vendor")
    table = filtered.copy()
    if search:
        mask = table["Description"].str.contains(search, case=False, na=False) | table["Vendor"].str.contains(search, case=False, na=False)
        table = table[mask]
    st.dataframe(table.sort_values("Amount", ascending=False), use_container_width=True, hide_index=True)

elif page == "Budget Monitoring":
    st.subheader("Budget Monitoring")
    total_allocated = budget_compare["Allocated Budget"].sum()
    total_actual = budget_compare["Actual Spending"].sum()
    remaining = total_allocated - total_actual
    utilization = total_actual / total_allocated * 100 if total_allocated else 0
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Allocated budget", f"${total_allocated:,.0f}")
    c2.metric("Actual expenses", f"${total_actual:,.0f}")
    c3.metric("Remaining budget", f"${remaining:,.0f}")
    c4.metric("Utilization", f"{utilization:.1f}%")
    st.caption("Budget values use the full budget dataset; actual spending reflects the selected filters.")

    if budget_compare.empty:
        empty_chart()
    else:
        fig = px.bar(budget_compare.head(20), x="Department", y="Utilization %",
                     color="Status", barmode="group",
                     color_discrete_map={"Within budget": "#55A38B", "Near limit": "#D9A441", "Over budget": "#C85C5C"})
        fig.add_hline(y=100, line_dash="dash", line_color="#9CA3AF")
        fig.update_layout(height=390, margin=dict(l=10,r=10,t=20,b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Budget comparison")
    st.dataframe(budget_compare, use_container_width=True, hide_index=True)
    overruns = budget_compare[budget_compare["Status"] == "Over budget"]
    if not overruns.empty:
        st.error("Biggest budget overruns")
        for _, row in overruns.head(5).iterrows():
            st.markdown(f"**{row['Department']} — {row['Category']}**: "
                        f"${abs(row['Remaining Budget']):,.2f} over budget "
                        f"({row['Utilization %']:.1f}% utilized)")
    else:
        st.success("No department/category areas are currently over budget.")

elif page == "AI Insights":
    st.subheader("AI-generated management insights")
    st.caption("Statistical observations are data-based; recommendations are management suggestions.")
    if st.button("Generate / regenerate report", type="primary"):
        st.session_state.insight_report = None

    aggregated = {"department": departments_table, "category": categories_table,
                  "monthly": monthly, "budget": budget_compare}
    report = generate_insights(summary, aggregated, anomalies)
    st.session_state.insight_report = report
    st.caption(f"Source: {report.get('Source', 'Unknown')}")
    if "API Error" in report:
        st.warning(report["API Error"])

    if "Generated Report" in report:
        st.markdown(report["Generated Report"])
    else:
        st.markdown("### Executive Summary")
        st.write(report["Executive Summary"])
        st.markdown("### Key Findings")
        for item in report["Key Findings"]:
            st.markdown(f"- {item}")
        st.markdown("### Areas Requiring Attention")
        for item in report["Areas Requiring Attention"]:
            st.markdown(f"- {item}")
        st.markdown("### Recommendations")
        for item in report["Recommendations"]:
            st.markdown(f"- {item}")

    st.divider()
    st.subheader("Potential anomalies")
    st.caption("These flags indicate items requiring manual review, not proof of fraud.")
    if anomalies.empty:
        st.success("No transactions matched the configured anomaly rules.")
    else:
        st.dataframe(anomalies, use_container_width=True, hide_index=True)

elif page == "Reports & Export":
    st.subheader("Reports & Export")
    st.caption("Exports use the currently selected date, department, and category filters.")

    steps = [
        ("Upload expense data", True),
        ("Validate and clean", True),
        ("Calculate summaries", True),
        ("Compare against budgets", True),
        ("Identify anomalies", True),
        ("Generate insights", True),
        ("Export report", False),
    ]
    cols = st.columns(len(steps))
    for col, (name, complete) in zip(cols, steps):
        with col:
            icon = "✓" if complete else "○"
            st.markdown(f'<div class="status-card"><b>{icon} {name}</b></div>', unsafe_allow_html=True)

    excel_bytes = build_excel_report(filtered, monthly, departments_table, categories_table,
                                     budget_compare, anomalies, summary)
    st.download_button("Download formatted Excel report", excel_bytes,
                       file_name="spendwise_report.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    st.download_button("Download cleaned transactions CSV",
                       filtered.to_csv(index=False).encode("utf-8"),
                       file_name="spendwise_cleaned_transactions.csv", mime="text/csv")

    aggregated = {"department": departments_table, "category": categories_table,
                  "monthly": monthly, "budget": budget_compare}
    report = generate_insights(summary, aggregated, anomalies)
    if "Generated Report" in report:
        management_text = report["Generated Report"]
    else:
        management_text = "# SpendWise Management Summary\n\n"
        management_text += "## Executive Summary\n" + report["Executive Summary"] + "\n\n"
        management_text += "## Key Findings\n" + "\n".join("- " + x for x in report["Key Findings"]) + "\n\n"
        management_text += "## Areas Requiring Attention\n" + "\n".join("- " + x for x in report["Areas Requiring Attention"]) + "\n\n"
        management_text += "## Recommendations\n" + "\n".join("- " + x for x in report["Recommendations"])
    st.download_button("Download management summary (Markdown)",
                       management_text.encode("utf-8"),
                       file_name="spendwise_management_summary.md", mime="text/markdown")

    st.subheader("Automation Impact")
    manual_minutes = len(filtered) * 1.5
    automated_seconds = max(10, len(filtered) * 0.05)
    automated_minutes = automated_seconds / 60
    saved = manual_minutes - automated_minutes
    c1, c2, c3 = st.columns(3)
    c1.metric("Transactions processed", f"{len(filtered):,}")
    c1.metric("Data issues detected", st.session_state.cleaning_summary["excluded"])
    c2.metric("Anomalies flagged", f"{len(anomalies):,}")
    c2.metric("Reports generated", "3")
    c3.metric("Estimated manual time", f"{manual_minutes:.0f} min")
    c3.metric("Estimated automated time", f"{automated_minutes:.1f} min")
    st.caption(f"Estimated time saved: {saved:.0f} minutes. Estimates assume 1.5 minutes per transaction manually and 0.05 seconds per transaction in the automated workflow; actual results may vary.")
