"""
data_loader.py — reads the MCX branch Excel file into clean dataframes.

Sheet layout:
- Daily_Client_History        : Date + branch columns
- Weekly_Client_History       : Week + branch columns
- Monthly_Client_History      : Month + branch columns
- Traded_Clients              : Date + Total Traded Clients, FUT, OPT
- Daily_Revenue_History       : Date + branch columns
- Monthly_Revenue_History     : Month + branch columns
- Monthly Volume_History      : Month + branch columns
- Most Traded Scripts_History : FUTURE & OPTION blocks (Date + script columns)
"""

from pathlib import Path
import pandas as pd

SHEET_DAILY_CLIENTS = "Daily_Client_History"
SHEET_WEEKLY_CLIENTS = "Weekly_Client_History"
SHEET_MONTHLY_CLIENTS = "Monthly_Client_History"
SHEET_TRADED_CLIENTS = "Traded_Clients"
SHEET_DAILY_REVENUE = "Daily_Revenue_History"
SHEET_MONTHLY_REVENUE = "Monthly_Revenue_History"
SHEET_VOLUME = "Monthly Volume_History"
SHEET_SCRIPTS = "Most Traded Scripts_History"

DATE_ID_ALIASES = {"date"}
MONTH_ID_ALIASES = {"month"}
WEEK_ID_ALIASES = {"week"}


def _canonical_id_col(df):
    """Detect the id column (Date, Week, or Month) regardless of case, rename to canonical."""
    first_col = df.columns[0]
    lowered = str(first_col).strip().lower()
    if lowered in DATE_ID_ALIASES:
        return df.rename(columns={first_col: "Date"}), "Date"
    if lowered in MONTH_ID_ALIASES:
        return df.rename(columns={first_col: "Month"}), "Month"
    if lowered in WEEK_ID_ALIASES:
        return df.rename(columns={first_col: "Week"}), "Week"
    return df, first_col


def _read_wide_raw(path, sheet):
    """Read a Date/Week/Month + branch-columns sheet, drop rows with no data yet."""
    df = pd.read_excel(path, sheet_name=sheet)
    df, id_col = _canonical_id_col(df)
    branch_cols = [c for c in df.columns if c != id_col]
    
    # Coerce all branch columns to numeric to safely handle any text or strings
    for b in branch_cols:
        df[b] = pd.to_numeric(df[b], errors='coerce')
        
    df = df.dropna(subset=branch_cols, how="all").reset_index(drop=True)
    if id_col == "Date" and not df.empty:
        df["Date"] = pd.to_datetime(df["Date"])
    return df, id_col, branch_cols


def _reindex_branches(df, id_col, global_branches):
    """Add any globally-known branch columns missing from this sheet as NaN,
    and order columns consistently."""
    for b in global_branches:
        if b not in df.columns:
            df[b] = pd.NA
    ordered = [id_col] + list(global_branches)
    return df[ordered]


def _load_scripts_sheet(path, sheet):
    """
    Two header rows: row 1 has 'FUTURE'/'OPTION' labels, row 2 has the
    actual column names (Date, GOLD, SILVER, ... repeated per segment).
    Returns two long-format dataframes: Date, Script, TradeCount.
    """
    raw = pd.read_excel(path, sheet_name=sheet, header=1)

    date_cols = [c for c in raw.columns if str(c).startswith("Date")]
    empty = pd.DataFrame(columns=["Date", "Script", "TradeCount"])
    if len(date_cols) < 2:
        return empty, empty

    future_date_col, option_date_col = date_cols[0], date_cols[1]
    future_start = raw.columns.get_loc(future_date_col)
    option_start = raw.columns.get_loc(option_date_col)

    future_cols = [c for c in raw.columns[future_start:option_start]
                   if not str(c).startswith("Unnamed")]
    option_cols = [c for c in raw.columns[option_start:]
                   if not str(c).startswith("Unnamed")]

    def to_long(cols, date_col):
        sub = raw[cols].copy().rename(columns={date_col: "Date"})
        script_cols = [c for c in sub.columns if c != "Date"]
        sub = sub.dropna(subset=script_cols, how="all")
        if sub.empty:
            return empty.copy()
        sub["Date"] = pd.to_datetime(sub["Date"])
        long_df = sub.melt(id_vars="Date", value_vars=script_cols,
                            var_name="Script", value_name="TradeCount")
        long_df["Script"] = long_df["Script"].str.replace(r"\.\d+$", "", regex=True)
        long_df["TradeCount"] = pd.to_numeric(long_df["TradeCount"], errors='coerce')
        return long_df.dropna(subset=["TradeCount"])

    return to_long(future_cols, future_date_col), to_long(option_cols, option_date_col)


def load_all(path):
    """
    Returns (data_dict, error_message). data_dict is None on error.
    """
    if not Path(path).exists():
        return None, f"File not found: {path}"
    try:
        client_daily_raw, _, client_daily_cols = _read_wide_raw(path, SHEET_DAILY_CLIENTS)
        client_weekly_raw, _, client_weekly_cols = _read_wide_raw(path, SHEET_WEEKLY_CLIENTS)
        client_monthly_raw, _, client_monthly_cols = _read_wide_raw(path, SHEET_MONTHLY_CLIENTS)
        revenue_daily_raw, _, revenue_daily_cols = _read_wide_raw(path, SHEET_DAILY_REVENUE)
        revenue_monthly_raw, _, revenue_monthly_cols = _read_wide_raw(path, SHEET_MONTHLY_REVENUE)
        volume_raw, _, volume_cols = _read_wide_raw(path, SHEET_VOLUME)

        # Unified branch list across branch-based sheets
        global_branches = sorted(set(client_daily_cols) | set(client_weekly_cols) |
                                  set(client_monthly_cols) | set(revenue_daily_cols) |
                                  set(revenue_monthly_cols) | set(volume_cols))

        client_daily_df = _reindex_branches(client_daily_raw, "Date", global_branches)
        client_weekly_df = _reindex_branches(client_weekly_raw, "Week", global_branches)
        client_monthly_df = _reindex_branches(client_monthly_raw, "Month", global_branches)
        revenue_daily_df = _reindex_branches(revenue_daily_raw, "Date", global_branches)
        revenue_monthly_df = _reindex_branches(revenue_monthly_raw, "Month", global_branches)
        volume_df = _reindex_branches(volume_raw, "Month", global_branches)

        # Read Traded_Clients sheet
        traded_clients_raw = pd.read_excel(path, sheet_name=SHEET_TRADED_CLIENTS)
        traded_clients_df, _ = _canonical_id_col(traded_clients_raw)
        traded_clients_df = traded_clients_df.dropna(subset=["Total Traded Clients"], how="all").reset_index(drop=True)
        if "Date" in traded_clients_df.columns and not traded_clients_df.empty:
            traded_clients_df["Date"] = pd.to_datetime(traded_clients_df["Date"])
            for col in traded_clients_df.columns:
                if col != "Date":
                    traded_clients_df[col] = pd.to_numeric(traded_clients_df[col], errors='coerce')

        future_scripts, option_scripts = _load_scripts_sheet(path, SHEET_SCRIPTS)

        return {
            "client_daily_df": client_daily_df,
            "client_weekly_df": client_weekly_df,
            "client_monthly_df": client_monthly_df,
            "traded_clients_df": traded_clients_df,
            "revenue_daily_df": revenue_daily_df,
            "revenue_monthly_df": revenue_monthly_df,
            "volume_df": volume_df,
            "branches": global_branches,
            "future_scripts": future_scripts,
            "option_scripts": option_scripts,
        }, None
    except Exception as e:
        return None, f"Error reading file: {e}"


def available_branches(row, branches):
    """Branches that actually have a (non-null) numeric value in this row."""
    return [b for b in branches if b in row.index and pd.notna(row[b]) and pd.notna(pd.to_numeric(row[b], errors='coerce'))]