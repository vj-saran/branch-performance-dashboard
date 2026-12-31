"""
Branch Performance Dashboard

Navigation:
  ACTIVE CLIENT       -> Daily / Weekly / Monthly / Traded Clients
  REVENUE             -> Daily / Weekly / Monthly / Yearly / Volume / Custom Date Range
  MOST TRADED SCRIPTS -> FUT / OPT, each with Daily / Monthly / Custom Date Range
  BRANCH COMPARISON   -> Head-to-Head multi-branch side-by-side analysis

Run: streamlit run app.py
"""

import os
import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_option_menu import option_menu

from data_loader import load_all, available_branches
from aggregations import weekly_wide, monthly_long, weekly_long

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
EXCEL_PATH = os.environ.get("EXCEL_PATH", "branch_data.xlsx")
LOGO_PATH = os.environ.get("LOGO_PATH", "logo.png")
EXCHANGE_LOGO_PATH = os.environ.get("EXCHANGE_LOGO_PATH", "exchange_logo.png")

st.set_page_config(
    page_title="Branch Performance Dashboard",
    page_icon=LOGO_PATH if pd.io.common.file_exists(LOGO_PATH) else "📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize Session State for Theme & Authentication
if "theme_mode" not in st.session_state:
    st.session_state["theme_mode"] = "Dark"

if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

IS_DARK = (st.session_state["theme_mode"] == "Dark")

# ---------------------------------------------------------------------------
# DYNAMIC COLOR PALETTE & HIGH-CONTRAST CSS
# ---------------------------------------------------------------------------
ACCENT = "#8B5CF6" if IS_DARK else "#7C3AED"
BG_COLOR = "#0F1117" if IS_DARK else "#F8FAFC"
SIDEBAR_BG = "#161922" if IS_DARK else "#FFFFFF"
CARD_BG = "#1E222D" if IS_DARK else "#FFFFFF"
TEXT_COLOR = "#FFFFFF" if IS_DARK else "#0F172A"
SUBTEXT_COLOR = "#94A3B8" if IS_DARK else "#475569"
TAB_UNSELECTED = "#CBD5E1" if IS_DARK else "#334155"
BORDER_COLOR = "#2A2F3D" if IS_DARK else "#CBD5E1"
GRID_COLOR = "rgba(255,255,255,0.12)" if IS_DARK else "rgba(0,0,0,0.12)"

BRANCH_PALETTE = ["#8B5CF6", "#F5A623", "#22B07D", "#E4572E", "#3E92CC", "#D64BA0",
                  "#C9A227", "#4C9F70", "#B0413E", "#5B7DB1", "#8E6C88", "#3C9D9B"]

def branch_color_map(branches):
    return {b: BRANCH_PALETTE[i % len(BRANCH_PALETTE)] for i, b in enumerate(sorted(branches))}

def fmt_value(v, fmt):
    num = pd.to_numeric(v, errors='coerce')
    return "N/A" if pd.isna(num) else fmt.format(num)

px.defaults.template = "plotly_dark" if IS_DARK else "plotly_white"

st.markdown(f"""
<style>
    header[data-testid="stHeader"] {{
        display: none !important;
    }}
    .stApp {{
        background-color: {BG_COLOR} !important;
        color: {TEXT_COLOR} !important;
    }}
    section[data-testid="stSidebar"] {{
        background-color: {SIDEBAR_BG} !important;
        border-right: 1px solid {BORDER_COLOR} !important;
    }}
    .main .block-container,
    [data-testid="stMainBlockContainer"],
    [data-testid="stAppViewBlockContainer"] {{
        padding-top: 1.25rem !important;
        padding-bottom: 2rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        max-width: 100% !important;
    }}
    section[data-testid="stSidebar"] .block-container {{
        padding-top: 1.25rem !important;
        padding-left: 1.25rem !important;
        padding-right: 1.25rem !important;
    }}
    div[data-testid="stButton"] > button {{
        border-radius: 20px !important;
        border: 1px solid {BORDER_COLOR} !important;
        background-color: {CARD_BG} !important;
        color: {TEXT_COLOR} !important;
        font-weight: 600 !important;
        padding: 6px 16px !important;
        transition: all 0.2s ease-in-out;
    }}
    div[data-testid="stButton"] > button:hover {{
        border-color: {ACCENT} !important;
        color: {ACCENT} !important;
        box-shadow: 0 2px 8px rgba(139, 92, 246, 0.25) !important;
    }}
    div[data-baseweb="input"], div[data-baseweb="select"] > div {{
        background-color: {CARD_BG} !important;
        color: {TEXT_COLOR} !important;
        border: 1px solid {BORDER_COLOR} !important;
        border-radius: 8px !important;
    }}
    div[data-baseweb="input"] input {{
        color: {TEXT_COLOR} !important;
    }}
    label, [data-testid="stWidgetLabel"] p {{
        color: {TEXT_COLOR} !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }}
    .stTabs [data-baseweb="tab-list"] {{
        gap: 12px;
        margin-bottom: 0.8rem;
        border-bottom: 1px solid {BORDER_COLOR} !important;
        background-color: transparent !important;
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: transparent !important;
        padding: 8px 16px !important;
        opacity: 1 !important;
    }}
    .stTabs [data-baseweb="tab"] *,
    .stTabs button[role="tab"] * {{
        color: {TAB_UNSELECTED} !important;
        font-size: 0.95rem !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }}
    .stTabs [data-baseweb="tab"][aria-selected="true"] *,
    .stTabs button[role="tab"][aria-selected="true"] * {{
        color: {ACCENT} !important;
        font-weight: 700 !important;
        opacity: 1 !important;
    }}
    .stTabs [data-baseweb="tab-highlight-title"] {{
        background-color: {ACCENT} !important;
    }}
    [data-testid="stMetric"] {{ 
        background-color: {CARD_BG} !important; 
        border: 1px solid {BORDER_COLOR} !important;
        border-radius: 10px; 
        padding: 12px 14px; 
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
    }}
    [data-testid="stMetricLabel"] p {{ 
        font-weight: 600 !important; 
        color: {SUBTEXT_COLOR} !important; 
        font-size: 0.85rem !important;
    }}
    [data-testid="stMetricValue"] {{ 
        color: {TEXT_COLOR} !important; 
        font-weight: 800 !important; 
    }}
    h1, h2, h3, h4, h5, h6 {{
        color: {TEXT_COLOR} !important;
    }}
    .stCaption, caption {{
        color: {SUBTEXT_COLOR} !important;
    }}
    h1 {{ 
        font-weight: 800; 
        letter-spacing: -0.01em;
        margin-top: 0rem !important;
        margin-bottom: 0.2rem !important;
    }}
    h2, h3 {{ font-weight: 700; }}
    [data-testid="stExpander"] {{ 
        border-radius: 10px; 
        margin-top: 0.5rem; 
        background-color: {CARD_BG} !important;
        border: 1px solid {BORDER_COLOR} !important; 
    }}
    hr {{ margin: 0.8rem 0; border-color: {BORDER_COLOR} !important; }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# LOGIN AUTHENTICATION GATE (Styled like the Trade Dashboard)
# ---------------------------------------------------------------------------
if not st.session_state["authenticated"]:
    col_l, col_m, col_r = st.columns([1, 1.2, 1])
    with col_m:
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        with st.container(border=True):
            if pd.io.common.file_exists(LOGO_PATH):
                c1, c2, c3 = st.columns([1, 2, 1])
                with c2:
                    st.image(LOGO_PATH, width=160)
            
            st.markdown(f"<h3 style='text-align: center; color: {TEXT_COLOR}; margin-top: 10px; margin-bottom: 2px;'>Branch Performance Dashboard</h3>", unsafe_allow_html=True)
            st.markdown(f"<p style='text-align: center; color: {SUBTEXT_COLOR}; font-size: 0.85rem; margin-bottom: 20px;'>Sign in to access MCX analytics & trading reports</p>", unsafe_allow_html=True)
            
            login_user = st.text_input("Username", key="login_username")
            login_pass = st.text_input("Password", type="password", key="login_password")
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Sign In to Dashboard", use_container_width=True, key="login_btn"):
                if login_user == os.environ.get("DASHBOARD_ADMIN_USER", "admin") and login_pass == os.environ.get("DASHBOARD_ADMIN_PASS", "demo123"):
                    st.session_state["authenticated"] = True
                    st.rerun()
                else:
                    st.error("Invalid username or password. Please try again.")
        
        st.stop()


# ---------------------------------------------------------------------------
# LOAD DATA (Only runs after successful login)
# ---------------------------------------------------------------------------
data, error = load_all(EXCEL_PATH)

if error:
    st.error(error)
    st.stop()

client_daily_df = data["client_daily_df"]
client_weekly_df = data["client_weekly_df"]
client_monthly_df = data["client_monthly_df"]
traded_clients_df = data["traded_clients_df"]
revenue_daily_df = data["revenue_daily_df"]
revenue_monthly_df = data["revenue_monthly_df"]
volume_df = data["volume_df"]
BRANCHES = data["branches"]
future_scripts, option_scripts = data["future_scripts"], data["option_scripts"]

revenue_weekly_df = data.get("revenue_weekly_df")
if revenue_weekly_df is None and not revenue_daily_df.empty:
    revenue_weekly_df = weekly_wide(revenue_daily_df, BRANCHES)

COLOR_MAP = branch_color_map(BRANCHES)
st.divider()


# ---------------------------------------------------------------------------
# TOP HEADER & TOP-RIGHT THEME TOGGLE BUTTON
# ---------------------------------------------------------------------------
header_left, header_right = st.columns([0.82, 0.18], vertical_alignment="center")

with header_left:
    if pd.io.common.file_exists(LOGO_PATH):
        st.image(LOGO_PATH, width=220)
    
    st.write("") 
    
    title_col1, title_col2 = st.columns([0.22, 0.78], vertical_alignment="center")
    
    with title_col1:
        if pd.io.common.file_exists(EXCHANGE_LOGO_PATH):
            st.image(EXCHANGE_LOGO_PATH, width=150)
        else:
            st.markdown("#### 📊")
            
    with title_col2:
        st.markdown(
            f"<h1 style='font-size: 2.2rem; font-weight: 800; margin: 0; color: {TEXT_COLOR}; line-height: 1.1;'>Performance Dashboard</h1>", 
            unsafe_allow_html=True
        )
        
    st.caption(f"Data source: `{EXCEL_PATH}`")

with header_right:
    st.write("")  
    current_theme = st.session_state["theme_mode"]
    button_label = "☀ Light Mode" if current_theme == "Dark" else "🌙 Dark Mode"
    
    if st.button(button_label, key="theme_toggle_btn", use_container_width=True):
        st.session_state["theme_mode"] = "Light" if current_theme == "Dark" else "Dark"
        st.rerun()


# ---------------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------------------------
_menu_styles = {
    "container": {
        "padding": "6px",
        "background-color": SIDEBAR_BG,
        "border-radius": "10px",
        "border": f"1px solid {BORDER_COLOR}",
    },
    "icon": {"color": ACCENT, "font-size": "1rem"},
    "nav-link": {
        "font-size": "0.95rem",
        "text-align": "left",
        "margin": "4px 0",
        "border-radius": "8px",
        "padding": "10px 12px",
        "color": TEXT_COLOR,
        "background-color": "transparent",
        "--hover-color": "rgba(139, 92, 246, 0.15)",
    },
    "nav-link-selected": {
        "background-color": ACCENT,
        "color": "#FFFFFF",
        "font-weight": "700",
    },
}

with st.sidebar:
    st.markdown("##### Navigation")
    section = option_menu(
        menu_title=None,
        options=["Active Client", "Revenue", "Most Traded Scripts", "Branch Comparison"],
        icons=["people-fill", "cash-coin", "bar-chart-line-fill", "git-compare"],
        default_index=0,
        styles=_menu_styles,
    )
    st.divider()
    if st.button("🔄 Refresh data", use_container_width=True):
        st.rerun()
    st.write("")
    if st.button("🔒 Logout", use_container_width=True, key="logout_btn"):
        st.session_state["authenticated"] = False
        st.rerun()


# ---------------------------------------------------------------------------
# SHARED HELPERS & ENHANCED COMPONENTS
# ---------------------------------------------------------------------------
def branch_bar_chart(row, branches, y_title, title, unit=""):
    if not branches:
        st.info("No branch data available for this selection.")
        return
    vals = {}
    for b in branches:
        num = pd.to_numeric(row[b], errors='coerce')
        vals[b] = num if pd.notna(num) else 0
        
    chart_df = pd.DataFrame({"Branch": list(vals.keys()), y_title: list(vals.values())})
    fig = px.bar(chart_df, x="Branch", y=y_title, color="Branch",
                 color_discrete_map=COLOR_MAP, text_auto=True, title=title)
    
    if unit:
        fig.update_traces(texttemplate=f"%{{y:,.1f}} {unit}", textposition="outside")
        
    fig.update_layout(
        showlegend=False, 
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT_COLOR, size=12),
        title=dict(font=dict(color=TEXT_COLOR, size=15)),
        xaxis=dict(title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
        yaxis=dict(title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
        margin=dict(t=48, b=10, l=10, r=10)
    )
    st.plotly_chart(fig, width="stretch")


def branch_table(row, all_branches, value_label, fmt="{:,.0f}", export_key=""):
    valid_items = []
    total = 0
    for b in all_branches:
        if b in row.index and pd.notna(row[b]):
            val = pd.to_numeric(row[b], errors='coerce')
            if pd.notna(val):
                valid_items.append((b, val))
                total += val
                
    records = [{"Branch": b, value_label: fmt_value(val, fmt)} for b, val in valid_items]
    records.append({"Branch": "Total", value_label: fmt.format(total)})
    df_out = pd.DataFrame(records)
    st.dataframe(df_out, width="stretch", hide_index=True)

    csv_data = df_out.to_csv(index=False).encode('utf-8')
    st.download_button(
        label=f"📥 Download Table as CSV",
        data=csv_data,
        file_name=f"{value_label.lower().replace(' ', '_')}_export.csv",
        mime="text/csv",
        key=f"download_{export_key}"
    )


def executive_summary_banner(row, branches, label, fmt="{:,.0f}"):
    if not branches:
        return
    totals = {}
    total_val = 0
    for b in branches:
        v = pd.to_numeric(row[b], errors='coerce')
        if pd.notna(v):
            totals[b] = v
            total_val += v
            
    if not totals:
        return
        
    top_branch = max(totals, key=totals.get)
    top_val = totals[top_branch]
    share = (top_val / total_val * 100) if total_val > 0 else 0
    
    formatted_val = fmt.format(top_val)
    total_fmt = fmt.format(total_val)
    
    st.markdown(f"""
    <div style="background-color: {CARD_BG}; border: 1px solid {ACCENT}; border-radius: 10px; padding: 14px 18px; margin-bottom: 1rem; box-shadow: 0 4px 12px rgba(139, 92, 246, 0.15);">
        <span style="font-size: 1.05rem; font-weight: 700; color: {TEXT_COLOR};">🏆 Executive Spotlight:</span>
        <span style="color: {SUBTEXT_COLOR}; font-size: 0.95rem;"> Top performing branch is <b>{top_branch}</b> with <b>{formatted_val}</b> ({share:.1f}% of total {label.lower()} pool of {total_fmt}).</span>
    </div>
    """, unsafe_allow_html=True)


def kpis_for_row(row, branches, prefix, fmt="{:,.0f}", top_n=4, delta_val=None):
    if not branches:
        st.info("No branch data available for this selection.")
        return

    def get_val(b):
        if b not in row.index or pd.isna(row[b]):
            return -float("inf")
        val = pd.to_numeric(row[b], errors="coerce")
        return val if pd.notna(val) else -float("inf")

    sorted_branches = sorted(branches, key=get_val, reverse=True)
    top_branches = sorted_branches[:top_n]

    with st.container(border=True):
        cols = st.columns(len(top_branches) + 1, gap="medium")
        total = 0
        for b in branches:
            if b in row.index and pd.notna(row[b]):
                v = pd.to_numeric(row[b], errors="coerce")
                if pd.notna(v):
                    total += v
                    
        cols[0].metric(f"Total {prefix}", fmt.format(total), delta=delta_val)

        for i, b in enumerate(top_branches, start=1):
            val = pd.to_numeric(row[b], errors="coerce") if b in row.index else float("nan")
            cols[i].metric(f"🏆 #{i} {b}", fmt.format(val if pd.notna(val) else 0))


def professional_trend_view(df, x_col, branches, label, x_title, categorical=False):
    if not branches:
        return
    
    df_plot = df.copy()
    valid_branches = [b for b in branches if b in df_plot.columns and pd.to_numeric(df_plot[b], errors='coerce').notna().any()]
    if not valid_branches:
        st.info("No valid numeric data to display trend.")
        return

    sub_tab_heatmap, sub_tab_lines = st.tabs(["📊 Heatmap Matrix (All Branches)", "📈 Custom Line Chart (Select Branches)"])

    with sub_tab_heatmap:
        st.caption("A clean, clutter-free matrix showing performance intensity across all branches over time.")
        try:
            pivot_df = df_plot.set_index(x_col)[valid_branches].T
            pivot_df = pivot_df.apply(pd.to_numeric, errors='coerce')
            
            fig_hm = px.imshow(
                pivot_df,
                labels=dict(x=x_title, y="Branch", color=label),
                aspect="auto",
                color_continuous_scale="Purples"
            )
            fig_hm.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=TEXT_COLOR, size=12),
                xaxis=dict(title_text=x_title, title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR)),
                yaxis=dict(title_text="Branch", title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR)),
                margin=dict(t=20, b=10, l=10, r=10)
            )
            if categorical:
                fig_hm.update_xaxes(type="category")
            st.plotly_chart(fig_hm, width="stretch")
        except Exception as e:
            st.warning(f"Could not render heatmap: {e}")

    with sub_tab_lines:
        st.caption("Select specific branches to compare their individual trajectories clearly.")
        default_selection = valid_branches[:min(5, len(valid_branches))]
        selected_branches = st.multiselect("Select branches for line chart", options=valid_branches, default=default_selection, key=f"multiselect_{x_col}_{label}")
        
        if selected_branches:
            df_melted = df_plot.melt(
                id_vars=[x_col],
                value_vars=selected_branches,
                var_name="Branch",
                value_name=label
            ).dropna(subset=[label])

            fig_line = px.line(
                df_melted,
                x=x_col,
                y=label,
                color="Branch",
                markers=True,
                color_discrete_map=COLOR_MAP
            )
            if categorical:
                fig_line.update_xaxes(type="category")
                
            fig_line.update_layout(
                legend_title_text="Branch",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=TEXT_COLOR, size=12),
                xaxis=dict(title_text=x_title, title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
                yaxis=dict(title_text=label, title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
                margin=dict(t=20, b=10, l=10, r=10)
            )
            st.plotly_chart(fig_line, width="stretch")
        else:
            st.info("Please select at least one branch above.")


def daily_view(df, label, fmt="{:,.0f}", key_prefix="", unit=""):
    if df.empty or "Date" not in df.columns:
        st.info(f"No daily {label.lower()} data available yet.")
        return

    dates = sorted(df["Date"].dropna().dt.date.unique())
    if not dates:
        st.info(f"No valid dates found for {label.lower()}.")
        return

    picked = st.date_input(f"Select date ({label})", value=dates[-1],
                           min_value=dates[0], max_value=dates[-1], key=f"{key_prefix}_date")

    match = df[df["Date"].dt.date == picked]
    if match.empty:
        st.warning("No data entered for this date.")
        return

    row = match.iloc[0]
    avail = available_branches(row, BRANCHES)
    
    executive_summary_banner(row, avail, label, fmt)
    kpis_for_row(row, avail, label, fmt)
    st.write("")
    with st.container(border=True):
        branch_bar_chart(row, avail, label, f"{label} by Branch — {picked}", unit=unit)
        branch_table(row, BRANCHES, label, fmt, export_key=f"{key_prefix}_daily")

    trend_branches = [b for b in BRANCHES if b in df.columns and pd.to_numeric(df[b], errors='coerce').notna().any()]
    if trend_branches:
        with st.expander(f"View {label.lower()} trend analysis over time"):
            professional_trend_view(df, "Date", trend_branches, label, "Date")


def weekly_direct_view(df, label, fmt="{:,.0f}", key_prefix="", unit=""):
    if df is None or df.empty:
        st.info(f"No weekly {label.lower()} data available yet.")
        return

    week_col = next((col for col in df.columns if "week" in col.lower()), None)
    if not week_col:
        st.info(f"No weekly column found for {label.lower()}.")
        return

    options = df[week_col].dropna().tolist()
    if not options:
        st.info(f"No valid weekly records found for {label.lower()}.")
        return

    picked = st.selectbox(f"Select week ({label})", options=options,
                          index=len(options) - 1, key=f"{key_prefix}_week")

    match = df[df[week_col] == picked]
    if match.empty:
        st.warning(f"No data found for week: {picked}")
        return

    row = match.iloc[0]
    avail = available_branches(row, BRANCHES)
    
    executive_summary_banner(row, avail, label, fmt)
    kpis_for_row(row, avail, label, fmt)
    st.write("")
    with st.container(border=True):
        branch_bar_chart(row, avail, label, f"Weekly {label} by Branch — {picked}", unit=unit)
        branch_table(row, BRANCHES, label, fmt, export_key=f"{key_prefix}_weekly")

    trend_branches = [b for b in BRANCHES if b in df.columns and pd.to_numeric(df[b], errors='coerce').notna().any()]
    if trend_branches:
        with st.expander(f"View weekly {label.lower()} trend analysis over time"):
            professional_trend_view(df, week_col, trend_branches, label, "Week", categorical=True)


def monthly_direct_view(df, label, fmt="{:,.0f}", key_prefix="", unit=""):
    if df.empty or "Month" not in df.columns:
        st.info(f"No monthly {label.lower()} data available yet.")
        return

    options = df["Month"].dropna().tolist()
    if not options:
        st.info(f"No valid monthly records found for {label.lower()}.")
        return

    picked = st.selectbox(f"Select month ({label})", options=options,
                          index=len(options) - 1, key=f"{key_prefix}_month")

    match = df[df["Month"] == picked]
    if match.empty:
        st.warning(f"No data found for month: {picked}")
        return

    row = match.iloc[0]
    avail = available_branches(row, BRANCHES)

    delta_str = None
    picked_idx = options.index(picked)
    if picked_idx > 0:
        prev_picked = options[picked_idx - 1]
        prev_match = df[df["Month"] == prev_picked]
        if not prev_match.empty:
            prev_row = prev_match.iloc[0]
            curr_tot = sum([pd.to_numeric(row[b], errors='coerce') for b in avail if pd.notna(row[b])])
            prev_tot = sum([pd.to_numeric(prev_row[b], errors='coerce') for b in avail if pd.notna(prev_row[b])])
            if prev_tot > 0:
                pct_change = ((curr_tot - prev_tot) / prev_tot) * 100
                delta_str = f"{pct_change:+.1f}% vs {prev_picked}"

    executive_summary_banner(row, avail, label, fmt)
    kpis_for_row(row, avail, label, fmt, delta_val=delta_str)
    st.write("")
    with st.container(border=True):
        branch_bar_chart(row, avail, label, f"Monthly {label} by Branch — {picked}", unit=unit)
        branch_table(row, BRANCHES, label, fmt, export_key=f"{key_prefix}_monthly")

    trend_branches = [b for b in BRANCHES if b in df.columns and pd.to_numeric(df[b], errors='coerce').notna().any()]
    if trend_branches:
        with st.expander(f"View monthly {label.lower()} trend analysis over time"):
            professional_trend_view(df, "Month", trend_branches, label, "Month", categorical=True)


def yearly_rollup_from_monthly_view(df, label, fmt="{:,.0f}", key_prefix=""):
    if df.empty or "Month" not in df.columns:
        st.info(f"No monthly {label.lower()} data available to rollup into yearly data.")
        return
    d = df.copy()
    
    d["ParsedDate"] = pd.to_datetime(d["Month"], errors='coerce')
    if d["ParsedDate"].notna().any():
        d["Year"] = d["ParsedDate"].dt.year
    else:
        d["Year"] = d["Month"].astype(str).str.extract(r'(\d{4})')[0]
        d["Year"] = pd.to_numeric(d["Year"], errors='coerce')
        
    d = d.dropna(subset=["Year"])
    if d.empty:
        st.info("Could not extract year from the monthly records.")
        return
        
    d["Year"] = d["Year"].astype(int)
    year_cols = [b for b in BRANCHES if b in d.columns]
    for b in year_cols:
        d[b] = pd.to_numeric(d[b], errors='coerce')
        
    grouped = d.groupby("Year", as_index=False)[year_cols].sum()
    options = sorted(grouped["Year"].dropna().unique())
    if not options:
        st.info("No valid yearly records found.")
        return

    picked = st.selectbox(f"Select year ({label} — from Monthly)", options=options, index=len(options)-1, key=f"{key_prefix}_year")
    match = grouped[grouped["Year"] == picked]
    if match.empty:
        st.warning(f"No data found for year: {picked}")
        return

    row = match.iloc[0]
    avail = available_branches(row, BRANCHES)
    
    delta_str = None
    picked_idx = options.index(picked)
    if picked_idx > 0:
        prev_picked = options[picked_idx - 1]
        prev_match = grouped[grouped["Year"] == prev_picked]
        if not prev_match.empty:
            prev_row = prev_match.iloc[0]
            curr_tot = sum([pd.to_numeric(row[b], errors='coerce') for b in avail if pd.notna(row[b])])
            prev_tot = sum([pd.to_numeric(prev_row[b], errors='coerce') for b in avail if pd.notna(prev_row[b])])
            if prev_tot > 0:
                pct_change = ((curr_tot - prev_tot) / prev_tot) * 100
                delta_str = f"{pct_change:+.1f}% vs {prev_picked}"

    executive_summary_banner(row, avail, f"{label} ({picked})", fmt)
    kpis_for_row(row, avail, f"{label} (Yearly Rollup)", fmt, delta_val=delta_str)
    st.write("")
    with st.container(border=True):
        branch_bar_chart(row, avail, label, f"Yearly {label} by Branch (from Monthly) — {picked}")
        branch_table(row, BRANCHES, label, fmt, export_key=f"{key_prefix}_yearly")


def custom_range_revenue_view(df, label, fmt="₹{:,.0f}", key_prefix=""):
    if df.empty or "Date" not in df.columns:
        st.info(f"No daily {label.lower()} data available for custom range.")
        return
    
    min_date = df["Date"].min().date()
    max_date = df["Date"].max().date()
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date, key=f"{key_prefix}_start")
    with col2:
        end_date = st.date_input("End Date", value=max_date, min_value=min_date, max_value=max_date, key=f"{key_prefix}_end")
        
    if start_date > end_date:
        st.error("Error: Start date cannot be after end date.")
        return
        
    mask = (df["Date"].dt.date >= start_date) & (df["Date"].dt.date <= end_date)
    filtered_df = df.loc[mask]
    
    if filtered_df.empty:
        st.warning("No data found for the selected date range.")
        return
        
    branch_cols = [b for b in BRANCHES if b in filtered_df.columns]
    summed_row = filtered_df[branch_cols].apply(pd.to_numeric, errors='coerce').sum()
    
    avail = available_branches(summed_row, BRANCHES)
    executive_summary_banner(summed_row, avail, f"{label} (Custom Range)", fmt)
    kpis_for_row(summed_row, avail, f"{label} (Custom Range)", fmt)
    st.write("")
    with st.container(border=True):
        branch_bar_chart(summed_row, avail, label, f"Custom Range {label} by Branch ({start_date} to {end_date})", unit="")
        branch_table(summed_row, BRANCHES, label, fmt, export_key=f"{key_prefix}_custom")


def branch_comparison_section():
    """Feature 3: Head-to-Head Branch Comparison View with Chronological Sorting"""
    st.header("⚖️ Head-to-Head Branch Comparison")
    st.caption("Compare multiple specific branches side-by-side on performance trajectories.")

    col_m, col_t = st.columns(2)
    with col_m:
        metric_choice = st.selectbox("Select Metric", ["Revenue", "Active Clients"], key="comp_metric")
    with col_t:
        freq_choice = st.selectbox("Select Frequency", ["Monthly", "Daily"], key="comp_freq")

    if metric_choice == "Revenue":
        df = revenue_monthly_df if freq_choice == "Monthly" else revenue_daily_df
        x_col = "Month" if freq_choice == "Monthly" else "Date"
        fmt = "₹{:,.0f}"
    else:
        df = client_monthly_df if freq_choice == "Monthly" else client_daily_df
        x_col = "Month" if freq_choice == "Monthly" else "Date"
        fmt = "{:,.0f}"

    if df.empty or x_col not in df.columns:
        st.info(f"No {freq_choice.lower()} data available for {metric_choice}.")
        return

    valid_branches = [b for b in BRANCHES if b in df.columns and pd.to_numeric(df[b], errors='coerce').notna().any()]
    if not valid_branches:
        st.info("No valid branch data available.")
        return

    selected_branches = st.multiselect(
        "Select Branches to Compare (Choose 2 or more)",
        options=valid_branches,
        default=valid_branches[:min(3, len(valid_branches))],
        key="comp_branches"
    )

    if not selected_branches:
        st.warning("Please select at least one branch.")
        return

    # Chronological Sorting for Monthly/Daily
    df_plot = df.copy()
    if x_col == "Month":
        df_plot["_sort_date"] = pd.to_datetime(df_plot["Month"], errors='coerce')
        df_plot = df_plot.sort_values("_sort_date")
        sorted_months = df_plot["Month"].dropna().unique().tolist()
        df_plot["Month"] = pd.Categorical(df_plot["Month"], categories=sorted_months, ordered=True)
        df_plot = df_plot.drop(columns=["_sort_date"])
    else:
        df_plot = df_plot.sort_values(x_col)

    df_melted = df_plot.melt(
        id_vars=[x_col],
        value_vars=selected_branches,
        var_name="Branch",
        value_name="Value"
    ).dropna(subset=["Value"])

    df_melted["Value"] = pd.to_numeric(df_melted["Value"], errors='coerce')

    with st.container(border=True):
        fig = px.line(
            df_melted,
            x=x_col,
            y="Value",
            color="Branch",
            markers=True,
            color_discrete_map=COLOR_MAP,
            title=f"Head-to-Head Trajectory: {metric_choice} ({freq_choice})"
        )
        if freq_choice == "Monthly":
            fig.update_xaxes(type="category")

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=TEXT_COLOR, size=12),
            title=dict(font=dict(color=TEXT_COLOR, size=15)),
            xaxis=dict(title_text=x_col, title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
            yaxis=dict(title_text=metric_choice, title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
            margin=dict(t=48, b=10, l=10, r=10)
        )
        st.plotly_chart(fig, width="stretch")

    with st.container(border=True):
        st.subheader("📋 Comparative Data Table")
        
        pivot_tbl = df_plot[[x_col] + selected_branches].copy()
        pivot_tbl = pivot_tbl.dropna(subset=selected_branches, how="all").reset_index(drop=True)

        st.dataframe(pivot_tbl, width="stretch", hide_index=True)

        csv_data = pivot_tbl.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Comparison Table as CSV",
            data=csv_data,
            file_name=f"head_to_head_{metric_choice.lower()}_{freq_choice.lower()}.csv",
            mime="text/csv",
            key="download_head_to_head"
        )


def scripts_daily_view(df, segment):
    if df.empty or "Date" not in df.columns:
        st.info(f"No daily {segment} script data available yet.")
        return
    dates = sorted(df["Date"].dropna().dt.date.unique())
    if not dates:
        st.info(f"No valid dates found for {segment}.")
        return

    picked = st.date_input(f"Select date ({segment})", value=dates[-1],
                           min_value=dates[0], max_value=dates[-1], key=f"{segment}_daily")
    day_df = df[df["Date"].dt.date == picked].sort_values("TradeCount", ascending=False)
    if day_df.empty:
        st.warning("No data entered for this date.")
        return
    with st.container(border=True):
        left, right = st.columns([2, 1], gap="medium")
        with left:
            fig = px.bar(day_df, x="Script", y="TradeCount", color="Script", text_auto=True,
                         title=f"{segment} Trade Count by Script — {picked}")
            fig.update_layout(
                showlegend=False, 
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=TEXT_COLOR, size=12),
                title=dict(font=dict(color=TEXT_COLOR, size=15)),
                xaxis=dict(title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
                yaxis=dict(title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
                margin=dict(t=48, b=10, l=10, r=10)
            )
            st.plotly_chart(fig, width="stretch")
        with right:
            st.dataframe(day_df[["Script", "TradeCount"]].reset_index(drop=True),
                         width="stretch", hide_index=True)
            csv_data = day_df[["Script", "TradeCount"]].to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"{segment}_script_daily.csv",
                mime="text/csv",
                key=f"dl_script_daily_{segment}"
            )


def scripts_monthly_view(df, segment):
    mo = monthly_long(df)
    if mo.empty or "MonthLabel" not in mo.columns:
        st.info(f"No monthly {segment} script data available yet.")
        return
    options = sorted(mo["MonthLabel"].unique(), key=lambda x: pd.to_datetime(x, format="%b %Y"))
    if not options:
        st.info(f"No valid monthly records found for {segment}.")
        return

    picked = st.selectbox(f"Select month ({segment})", options=options,
                          index=len(options) - 1, key=f"{segment}_monthly")
    month_df = mo[mo["MonthLabel"] == picked].sort_values("TradeCount", ascending=False)
    if month_df.empty:
        st.warning("No data found for this month.")
        return

    with st.container(border=True):
        left, right = st.columns([2, 1], gap="medium")
        with left:
            fig = px.bar(month_df, x="Script", y="TradeCount", color="Script", text_auto=True,
                         title=f"{segment} Trade Count by Script — {picked}")
            fig.update_layout(
                showlegend=False, 
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=TEXT_COLOR, size=12),
                title=dict(font=dict(color=TEXT_COLOR, size=15)),
                xaxis=dict(title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
                yaxis=dict(title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
                margin=dict(t=48, b=10, l=10, r=10)
            )
            st.plotly_chart(fig, width="stretch")
        with right:
            st.dataframe(month_df[["Script", "TradeCount"]].reset_index(drop=True),
                         width="stretch", hide_index=True)
            csv_data = month_df[["Script", "TradeCount"]].to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"{segment}_script_monthly.csv",
                mime="text/csv",
                key=f"dl_script_monthly_{segment}"
            )


def custom_range_scripts_view(df, segment, key_prefix=""):
    if df.empty or "Date" not in df.columns:
        st.info(f"No daily {segment} script data available for custom range.")
        return
        
    min_date = df["Date"].min().date()
    max_date = df["Date"].max().date()
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input(f"Start Date ({segment})", value=min_date, min_value=min_date, max_value=max_date, key=f"{key_prefix}_{segment}_start")
    with col2:
        end_date = st.date_input(f"End Date ({segment})", value=max_date, min_value=min_date, max_value=max_date, key=f"{key_prefix}_{segment}_end")
        
    if start_date > end_date:
        st.error("Error: Start date cannot be after end date.")
        return
        
    mask = (df["Date"].dt.date >= start_date) & (df["Date"].dt.date <= end_date)
    filtered_df = df.loc[mask]
    
    if filtered_df.empty:
        st.warning("No script data found for the selected date range.")
        return
        
    grouped = filtered_df.groupby("Script", as_index=False)["TradeCount"].sum().sort_values("TradeCount", ascending=False)
    
    with st.container(border=True):
        left, right = st.columns([2, 1], gap="medium")
        with left:
            fig = px.bar(grouped, x="Script", y="TradeCount", color="Script", text_auto=True,
                         title=f"{segment} Trade Count by Script (Custom Range: {start_date} to {end_date})")
            fig.update_layout(
                showlegend=False, 
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=TEXT_COLOR, size=12),
                title=dict(font=dict(color=TEXT_COLOR, size=15)),
                xaxis=dict(title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
                yaxis=dict(title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
                margin=dict(t=48, b=10, l=10, r=10)
            )
            st.plotly_chart(fig, width="stretch")
        with right:
            st.dataframe(grouped.reset_index(drop=True), width="stretch", hide_index=True)
            csv_data = grouped.reset_index(drop=True).to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"{segment}_script_custom_range.csv",
                mime="text/csv",
                key=f"dl_script_custom_{segment}"
            )


# ---------------------------------------------------------------------------
# ACTIVE CLIENT SECTION
# ---------------------------------------------------------------------------
if section == "Active Client":
    st.header("👥 Active Clients")
    tab_daily, tab_weekly, tab_monthly, tab_traded = st.tabs(
        ["Daily", "Weekly", "Monthly", "Traded Clients"]
    )
    with tab_daily:
        daily_view(client_daily_df, "Active Clients", key_prefix="client")
    with tab_weekly:
        weekly_direct_view(client_weekly_df, "Active Clients", key_prefix="client")
    with tab_monthly:
        monthly_direct_view(client_monthly_df, "Active Clients", key_prefix="client")
    with tab_traded:
        st.subheader("Traded Clients Summary")
        st.caption("Company-wide breakdown across Futures (FUT) and Options (OPT)")
        if traded_clients_df.empty or "Date" not in traded_clients_df.columns:
            st.info("No traded client data available yet.")
        else:
            dates = sorted(traded_clients_df["Date"].dropna().dt.date.unique())
            if not dates:
                st.info("No valid dates found in traded clients sheet.")
            else:
                picked_date = st.date_input("Select date (Traded Clients)", value=dates[-1],
                                            min_value=dates[0], max_value=dates[-1], key="traded_date")

                match = traded_clients_df[traded_clients_df["Date"].dt.date == picked_date]
                if match.empty:
                    st.warning("No data found for this date.")
                else:
                    row = match.iloc[0]

                    col1, col2, col3 = st.columns(3)
                    col1.metric("Total Traded Clients", f"{row['Total Traded Clients']:,.0f}" if pd.notna(row['Total Traded Clients']) else "N/A")
                    col2.metric("FUT Clients", f"{row['FUT']:,.0f}" if pd.notna(row['FUT']) else "N/A")
                    col3.metric("OPT Clients", f"{row['OPT']:,.0f}" if pd.notna(row['OPT']) else "N/A")

                    st.write("")
                    with st.container(border=True):
                        chart_data = pd.DataFrame({
                            "Segment": ["FUT", "OPT"],
                            "Traded Clients": [row["FUT"], row["OPT"]]
                        }).dropna()

                        fig = px.bar(chart_data, x="Segment", y="Traded Clients", color="Segment",
                                     text_auto=True, title=f"Segment Split — {picked_date}")
                        fig.update_layout(
                            showlegend=False, 
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color=TEXT_COLOR, size=12),
                            title=dict(font=dict(color=TEXT_COLOR, size=15)),
                            xaxis=dict(title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
                            yaxis=dict(title_font=dict(color=TEXT_COLOR), tickfont=dict(color=TEXT_COLOR), gridcolor=GRID_COLOR),
                            margin=dict(t=48, b=10, l=10, r=10)
                        )
                        st.plotly_chart(fig, width="stretch")

                        display_df = traded_clients_df.copy()
                        display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
                        st.dataframe(display_df, width="stretch", hide_index=True)
                        
                        csv_data = display_df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download Traded Clients Table as CSV",
                            data=csv_data,
                            file_name="traded_clients_export.csv",
                            mime="text/csv",
                            key="download_traded_clients"
                        )

# ---------------------------------------------------------------------------
# REVENUE SECTION
# ---------------------------------------------------------------------------
elif section == "Revenue":
    st.header("💰 Revenue")
    tab_daily, tab_weekly, tab_monthly, tab_yearly, tab_volume, tab_custom = st.tabs(
        ["Daily", "Weekly", "Monthly", "Yearly", "Volume", "Custom Date Range"]
    )
    with tab_daily:
        daily_view(revenue_daily_df, "Revenue", fmt="₹{:,.0f}", key_prefix="revenue")
    with tab_weekly:
        weekly_direct_view(revenue_weekly_df, "Revenue", fmt="₹{:,.0f}", key_prefix="revenue")
    with tab_monthly:
        monthly_direct_view(revenue_monthly_df, "Revenue", fmt="₹{:,.0f}", key_prefix="revenue")
    with tab_yearly:
        yearly_rollup_from_monthly_view(revenue_monthly_df, "Revenue", fmt="₹{:,.0f}", key_prefix="revenue_monthly_yearly")
    with tab_volume:
        st.subheader("Monthly Volume")
        st.caption("Entered directly at month-end — not aggregated from daily data.")
        monthly_direct_view(volume_df, "Volume", key_prefix="volume", unit="Cr")
    with tab_custom:
        st.subheader("Custom Date Range Revenue Summary")
        st.caption("Select a custom date range to sum branch revenues across daily records.")
        custom_range_revenue_view(revenue_daily_df, "Revenue", fmt="₹{:,.0f}", key_prefix="revenue_custom")

# ---------------------------------------------------------------------------
# MOST TRADED SCRIPTS SECTION
# ---------------------------------------------------------------------------
elif section == "Most Traded Scripts":
    st.header("📈 Most Traded Scripts")
    st.caption("Company-wide (not split by branch)")
    segment = option_menu(
        menu_title=None, options=["FUT", "OPT"],
        icons=["graph-up", "graph-up-arrow"], orientation="horizontal",
        styles=_menu_styles,
    )
    scripts_df = future_scripts if segment == "FUT" else option_scripts
    tab_daily, tab_monthly, tab_custom = st.tabs(["Daily", "Monthly", "Custom Date Range"])
    with tab_daily:
        scripts_daily_view(scripts_df, segment)
    with tab_monthly:
        scripts_monthly_view(scripts_df, segment)
    with tab_custom:
        st.subheader("Custom Date Range Script Trades")
        st.caption("Select a custom date range to aggregate trade counts across daily script records.")
        custom_range_scripts_view(scripts_df, segment, key_prefix="script_custom")

# ---------------------------------------------------------------------------
# BRANCH COMPARISON SECTION
# ---------------------------------------------------------------------------
elif section == "Branch Comparison":
    branch_comparison_section()