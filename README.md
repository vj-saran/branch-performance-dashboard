<p align="center">
  <img src="docs/banner.jpg" alt="Branch Performance Dashboard" width="100%" />
</p>

<h1 align="center">Branch Performance Dashboard</h1>

<p align="center">
  A responsive Streamlit analytics dashboard for tracking branch active clients, revenue, trading volume, most-traded scripts, and head-to-head branch comparisons directly from Excel workbooks.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Plotly-Charts-3F4F75?style=flat-square&logo=plotly&logoColor=white" alt="Plotly" />
  <img src="https://img.shields.io/badge/Pandas-OpenPyXL-150458?style=flat-square&logo=pandas&logoColor=white" alt="Pandas & OpenPyXL" />
</p>

---

## Navigation & Views

```text
ACTIVE CLIENT       -> Daily / Weekly / Monthly / Traded Clients
REVENUE             -> Daily / Weekly / Monthly / Yearly / Volume / Custom Date Range
MOST TRADED SCRIPTS -> FUT / OPT (Daily, Monthly, Custom Date Range)
BRANCH COMPARISON   -> Head-to-Head multi-branch side-by-side analysis
```

## Architecture

```mermaid
flowchart LR
    XLS["Excel Workbook (.xlsx)"] --> LOAD["data_loader.py (Unified Branch Index)"]
    LOAD --> AGG["aggregations.py (Mon-Fri & Monthly Rollups)"]
    AGG --> APP["app.py (Streamlit + Plotly UI)"]
    GEN["generate_sample_data.py"] -.->|Creates sample data| XLS
```

## Data Model

Active clients is a **snapshot count** (never summed across days), while revenue and volume are additive flows:

| Section | Daily | Weekly | Monthly |
|---|---|---|---|
| **Active Clients** | `Daily_Client_History` | Pending sheet placeholder | `Monthly_Client_History` |
| **Revenue** | `Daily_Revenue_History` | Mon–Fri rollup of daily | `Monthly_Revenue_History` |
| **Volume** | — | — | `Monthly Volume_History` |
| **Most Traded Scripts** | `Most Traded Scripts_History` | — | Rollup of daily |

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate sample data & run
```bash
python generate_sample_data.py   # creates sample branch_data.xlsx
streamlit run app.py
```

### 3. Configuration (Environment Variables)
Real paths and login credentials are configured via environment variables (no secrets committed):

| Variable | Default (Demo) | Purpose |
|---|---|---|
| `EXCEL_PATH` | `branch_data.xlsx` | Local or shared path to your Excel workbook |
| `DASHBOARD_ADMIN_USER` | `admin` | Dashboard login username |
| `DASHBOARD_ADMIN_PASS` | `demo123` | Dashboard login password |

### Viewing on mobile / LAN
```bash
streamlit run app.py --server.address=0.0.0.0
```

## Key Design Highlights

- **Unified Branch List** — Normalizes differing branch codes across sheets so tables remain complete (`N/A` where missing) while charts omit misleading zero bars.
- **Live Refresh** — Reads fresh Excel data on load so updates appear immediately without a database.
- **Consistent Theme & Colors** — Supports Dark/Light toggle with fixed branch colors across every chart.

## Project Structure

```text
branch-performance-dashboard/
├── docs/
│   └── banner.jpg               # Project cover illustration
├── app.py                       # Main Streamlit dashboard UI
├── data_loader.py               # Excel parsing & unified branch index
├── aggregations.py              # Weekly/monthly rollup helpers
├── generate_sample_data.py      # Synthetic workbook generator for demos
└── requirements.txt
```

---

<p align="center">Built by <strong>Saran VJ</strong> · IT Infrastructure &amp; Operations Automation</p>
