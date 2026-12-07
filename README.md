<div align="center">

# SpendWise

### Expense analytics and management reporting in one local dashboard

Clean expense data, understand spending patterns, monitor budgets, review unusual transactions, and export reports from a simple Streamlit app.

</div>

<p align="center">
  <img src="screenshots/Overview.png" alt="SpendWise overview dashboard" width="100%">
</p>

## What is SpendWise?

SpendWise is a local Python application for teams that currently prepare expense reports by hand in spreadsheets. It combines data validation, interactive analysis, budget monitoring, explainable anomaly flags, optional AI-assisted summaries, and report exports in one workflow.

The app starts with reproducible sample transactions, or you can upload your own `.xlsx` expense workbook. Data is processed in the current Streamlit session; the project does not require a database or hosted backend.

## Features

| Analyze | Monitor | Report |
| --- | --- | --- |
| Filter by date, department, and category | Compare spending with department/category budgets | Export formatted Excel workbooks |
| Explore monthly, department, category, and vendor trends | Identify over-budget and near-limit areas | Download cleaned transactions as CSV |
| Search transactions by vendor or description | Flag unusual amounts and duplicate patterns | Generate a management summary in Markdown |
| Review explainable transaction-level flags | Use deterministic sample data for demos | Use rule-based insights or optional OpenAI summaries |

## Screenshots

<table>
  <tr>
    <td align="center"><strong>Expense analysis</strong></td>
    <td align="center"><strong>Budget monitoring</strong></td>
  </tr>
  <tr>
    <td><img src="screenshots/ExpenseAnalysis.png" alt="SpendWise expense analysis page" width="100%"></td>
    <td><img src="screenshots/Budgetmonitoring.png" alt="SpendWise budget monitoring page" width="100%"></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><strong>AI-assisted management insights</strong></td>
  </tr>
  <tr>
    <td colspan="2"><img src="screenshots/Ai_insights.png" alt="SpendWise AI insights page" width="100%"></td>
  </tr>
</table>

## Run locally

### 1. Set up Python

From the project directory, create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install the app dependencies:

```powershell
python -m pip install streamlit pandas numpy plotly openpyxl python-dotenv
```

To enable OpenAI-generated reports, also install the optional client:

```powershell
python -m pip install openai
```

### 2. Start SpendWise

```powershell
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

### 3. Optional: configure OpenAI

Copy the example environment file and add your API key locally:

```powershell
Copy-Item .env.example .env
```

Then edit `.env`:

```dotenv
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4o-mini
```

Without a key, the app uses its built-in rule-based insights. If an OpenAI request fails, it reports the error and falls back to those local insights. The insights request sends calculated summaries and budget findings to OpenAI, not the transaction table. **Never commit `.env` or paste a real API key into source files.**

## Try the sample workbook

The repository includes [`data/sample_expenses.xlsx`](data/sample_expenses.xlsx), a synthetic workbook you can upload using **Upload Excel** in the sidebar. A CSV copy is also available at [`data/sample_expenses.csv`](data/sample_expenses.csv).

The upload workbook requires these columns:

| Required column | Description |
| --- | --- |
| `Date` | Transaction date |
| `Department` | Department responsible for the expense |
| `Category` | Expense category |
| `Description` | Short transaction description |
| `Vendor` | Supplier or merchant |
| `Amount` | Numeric amount; negative values are excluded |

`Payment Method` and `Status` are optional. Column names are normalized where possible. Rows with invalid dates or amounts are excluded, and the dashboard reports the import and exclusion counts.

## How analysis works

- **Budgets:** Sample budgets are generated locally for each department/category pair. Budget status is *Within budget* below 80% utilization, *Near limit* from 80% through 100%, and *Over budget* above 100%.
- **Anomaly flags:** Transactions are flagged for manual review if they exceed the configured amount threshold, are more than 2.5 times their category or department average, or share the same date, amount, vendor, and description as another transaction.
- **Duplicate handling:** Duplicate-like records are retained in the imported data and flagged for review; they are not automatically removed.
- **Automation estimates:** The report estimates time using 1.5 minutes per transaction for manual processing and 0.05 seconds per transaction for automation. These are planning assumptions, not measured results.

Anomaly flags are explainable indicators for human review, not proof of fraud or wrongdoing.

## Exports

The **Reports & Export** page provides:

- A formatted Excel workbook with an executive summary, trends, department/category summaries, budget comparison, anomaly report, and cleaned transactions.
- A CSV containing the currently filtered cleaned transactions.
- A Markdown management summary.

Exports reflect the selected date, department, and category filters.

## Project layout

```text
spendwise/
├── app.py
├── data/
│   ├── sample_expenses.csv
│   └── sample_expenses.xlsx
├── screenshots/
├── utils/
│   ├── ai_insights.py
│   ├── analytics.py
│   ├── anomaly_detection.py
│   ├── budget_analysis.py
│   ├── data_generator.py
│   ├── data_processing.py
│   └── report_export.py
├── .env.example
└── README.md
```

## Technology

Python · Streamlit · Pandas · NumPy · Plotly · OpenPyXL · python-dotenv · OpenAI API (optional)

## Current scope

SpendWise is a local demonstration and reporting tool. It does not persist uploaded data between sessions, provide user accounts or permissions, or replace a financial system of record. Budgets are generated sample values rather than a configurable budget import.
