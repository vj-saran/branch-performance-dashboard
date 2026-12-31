"""
aggregations.py — weekly and monthly rollups.

Weekly  = sum of Monday-Friday daily values within each ISO week.
Monthly = sum of all dates within each calendar month.
Applies to Active Clients, Revenue, and Most Traded Scripts.
Monthly Volume is NOT aggregated here — it's entered directly monthly.
"""

import pandas as pd


def weekly_wide(df, branch_cols):
    """Aggregate a Date + branch-columns dataframe into Mon-Fri weekly sums."""
    if df.empty:
        return df.assign(WeekStart=pd.NaT, WeekLabel=None) if "Date" in df.columns else df
    d = df.copy()
    d = d[d["Date"].dt.dayofweek < 5]  # Monday=0 ... Friday=4
    if d.empty:
        return pd.DataFrame(columns=["WeekStart", "WeekLabel"] + branch_cols)
    d["WeekStart"] = d["Date"] - pd.to_timedelta(d["Date"].dt.dayofweek, unit="D")
    
    # Ensure all branch columns are numeric before grouping and summing
    for b in branch_cols:
        if b in d.columns:
            d[b] = pd.to_numeric(d[b], errors='coerce')
            
    grouped = d.groupby("WeekStart", as_index=False)[branch_cols].sum(min_count=1)
    grouped = grouped.sort_values("WeekStart")
    grouped["WeekLabel"] = grouped["WeekStart"].dt.strftime("Week of %d-%b-%Y")
    return grouped


def monthly_wide(df, branch_cols):
    """Aggregate a Date + branch-columns dataframe into calendar-month sums."""
    if df.empty:
        return pd.DataFrame(columns=["MonthStart", "MonthLabel"] + branch_cols)
    d = df.copy()
    d["MonthStart"] = d["Date"].values.astype("datetime64[M]")
    
    for b in branch_cols:
        if b in d.columns:
            d[b] = pd.to_numeric(d[b], errors='coerce')
            
    grouped = d.groupby("MonthStart", as_index=False)[branch_cols].sum()
    grouped = grouped.sort_values("MonthStart")
    grouped["MonthLabel"] = grouped["MonthStart"].dt.strftime("%b %Y")
    return grouped


def weekly_long(df):
    """Aggregate a Date/Script/TradeCount long dataframe into Mon-Fri weekly sums."""
    if df.empty:
        return df
    d = df.copy()
    d = d[d["Date"].dt.dayofweek < 5]
    if d.empty:
        return pd.DataFrame(columns=["WeekStart", "WeekLabel", "Script", "TradeCount"])
    d["WeekStart"] = d["Date"] - pd.to_timedelta(d["Date"].dt.dayofweek, unit="D")
    d["TradeCount"] = pd.to_numeric(d["TradeCount"], errors='coerce')
    grouped = d.groupby(["WeekStart", "Script"], as_index=False)["TradeCount"].sum()
    grouped = grouped.sort_values("WeekStart")
    grouped["WeekLabel"] = grouped["WeekStart"].dt.strftime("Week of %d-%b-%Y")
    return grouped


def monthly_long(df):
    """Aggregate a Date/Script/TradeCount long dataframe into calendar-month sums."""
    if df.empty:
        return pd.DataFrame(columns=["MonthStart", "MonthLabel", "Script", "TradeCount"])
    d = df.copy()
    d["MonthStart"] = d["Date"].values.astype("datetime64[M]")
    d["TradeCount"] = pd.to_numeric(d["TradeCount"], errors='coerce')
    grouped = d.groupby(["MonthStart", "Script"], as_index=False)["TradeCount"].sum()
    grouped = grouped.sort_values("MonthStart")
    grouped["MonthLabel"] = grouped["MonthStart"].dt.strftime("%b %Y")
    return grouped