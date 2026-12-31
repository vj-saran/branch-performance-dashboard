"""
Generates a sample Excel file (branch_data.xlsx) matching the current
schema, so the dashboard can be tested end-to-end.

Sheets:
  Daily_Client_History     : Date + 3 branch columns
  Monthly_Client_History   : Month + 32 branch columns (entered directly)
  Daily_Revenue_History    : Date + 34 branch columns
  Monthly_Revenue_History  : Month + 34 branch columns (entered directly)
  Monthly Volume_History   : Month + 34 branch columns (2 different extra codes)
  Most Traded Scripts_History : FUTURE + OPTION blocks, Date-wise

Run: python generate_sample_data.py
"""

import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)

CORE_BRANCHES = ["VYSL", "VIZM", "VIJA", "TRPY", "TPUR", "TNAG", "SMNR", "SALM", "RACE",
                  "PNDY", "PART", "OLVR", "NSIK", "NAVI", "MDRI", "KRUR", "INDR", "FRAN",
                  "FLMK", "EROD", "ENZA", "DRCT", "DLHI", "RSPM", "KOLK", "MBAI", "DHPM",
                  "GKPR", "UJIN", "MFPR", "GOBI", "GPWL"]

DAILY_CLIENT_BRANCHES = ["FLMK", "NAVI", "OLVR"]
REVENUE_EXTRA = ["WLTH", "DWAS"]
VOLUME_EXTRA = ["DEWAS", "GURT"]

FUTURE_SCRIPTS = ["GOLD", "SILVER", "CRUDEOIL", "NATURALGAS", "COPPER", "ELECDMBL",
                  "GOLDM", "SILVERM", "CRUDEOILM", "NATGASMINI", "GOLDTEN",
                  "SILVER100", "GOLDGUINEA", "GOLDPETAL", "SILVERMIC"]
OPTION_SCRIPTS = ["GOLD", "SILVER", "CRUDEOIL", "NATURALGAS", "COPPER",
                  "GOLDM", "SILVERM", "CRUDEOILM", "NATGASMINI"]

N_DAYS = 45
start_date = datetime(2026, 8, 1)
dates = [start_date + timedelta(days=i) for i in range(N_DAYS)]
MONTHS = ["APRIL", "MAY", "JUNE", "JULY", "AUGUST"]


# --- Daily_Client_History ---
client_daily_rows = []
base_clients = {b: random.randint(150, 350) for b in DAILY_CLIENT_BRANCHES}
for d in dates:
    row = {"Date": d}
    for b in DAILY_CLIENT_BRANCHES:
        base_clients[b] += random.randint(-3, 5)
        row[b] = max(0, base_clients[b])
    client_daily_rows.append(row)
client_daily_df = pd.DataFrame(client_daily_rows)

# --- Monthly_Client_History ---
monthly_client_rows = []
for m in MONTHS:
    row = {"MONTH": m}
    for b in CORE_BRANCHES:
        row[b] = random.randint(1, 70)
    monthly_client_rows.append(row)
monthly_client_df = pd.DataFrame(monthly_client_rows)

# --- Daily_Revenue_History ---
revenue_branches = CORE_BRANCHES + REVENUE_EXTRA
revenue_daily_rows = []
for d in dates:
    row = {"DATE": d}
    for b in revenue_branches:
        row[b] = round(random.uniform(500, 20000), 2) if random.random() < 0.3 else None
    revenue_daily_rows.append(row)
revenue_daily_df = pd.DataFrame(revenue_daily_rows)

# --- Monthly_Revenue_History ---
monthly_revenue_rows = []
for m in MONTHS:
    row = {"MONTH": m}
    for b in revenue_branches:
        row[b] = round(random.uniform(1000, 150000), 2)
    monthly_revenue_rows.append(row)
monthly_revenue_df = pd.DataFrame(monthly_revenue_rows)

# --- Monthly Volume_History ---
volume_branches = CORE_BRANCHES + VOLUME_EXTRA
volume_rows = []
for m in MONTHS:
    row = {"MONTH": m}
    for b in volume_branches:
        row[b] = round(random.uniform(0.01, 200), 2)
    volume_rows.append(row)
volume_df = pd.DataFrame(volume_rows)

# --- Most Traded Scripts_History ---
future_data = {"Date": dates}
for s in FUTURE_SCRIPTS:
    base = random.randint(50, 800)
    future_data[s] = [max(0, base + random.randint(-30, 40)) for _ in dates]

option_data = {"Date": dates}
for s in OPTION_SCRIPTS:
    base = random.randint(50, 800)
    option_data[s] = [max(0, base + random.randint(-30, 40)) for _ in dates]

future_df = pd.DataFrame(future_data)
option_df = pd.DataFrame(option_data)

with pd.ExcelWriter("branch_data.xlsx", engine="openpyxl") as writer:
    client_daily_df.to_excel(writer, sheet_name="Daily_Client_History", index=False)
    monthly_client_df.to_excel(writer, sheet_name="Monthly_Client_History", index=False)
    revenue_daily_df.to_excel(writer, sheet_name="Daily_Revenue_History", index=False)
    monthly_revenue_df.to_excel(writer, sheet_name="Monthly_Revenue_History", index=False)
    volume_df.to_excel(writer, sheet_name="Monthly Volume_History", index=False)

    future_df.to_excel(writer, sheet_name="Most Traded Scripts_History",
                        index=False, startrow=1, startcol=0)
    option_start_col = len(future_df.columns) + 1
    option_df.to_excel(writer, sheet_name="Most Traded Scripts_History",
                        index=False, startrow=1, startcol=option_start_col)
    ws = writer.sheets["Most Traded Scripts_History"]
    ws.cell(row=1, column=1, value="FUTURE")
    ws.cell(row=1, column=option_start_col + 1, value="OPTION")

print("Sample file created: branch_data.xlsx")