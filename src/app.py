import html
import os
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from db_engine import (
    DEFAULT_DB_PATH,
    ROOT_DIR,
    STATUS_LABELS,
    cics_eod1_transaction,
    dec,
    ensure_ready,
    get_conn,
    get_next_open_exception,
    run_eod_batch,
)

st.set_page_config(
    page_title="Core Banking EOD & CICS Reconciliation Tower",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

ensure_ready()

# ---------------------------------------------------------------------------
# EXECUTIVE FINTECH DESIGN SYSTEM (Dark Navy, Neon Accents, Glassmorphic Cards)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Main canvas background */
    .stApp {
        background: radial-gradient(circle at 12% 10%, #111c3a 0%, #090e1d 45%, #060913 100%);
        color: #e2e8f0;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d152b 0%, #070b16 100%);
        border-right: 1px solid rgba(56, 189, 248, 0.16);
    }

    /* Hero Header */
    .hero-header {
        background: linear-gradient(135deg, rgba(30, 58, 138, 0.48) 0%, rgba(15, 23, 42, 0.85) 55%, rgba(6, 78, 59, 0.42) 100%);
        border: 1px solid rgba(56, 189, 248, 0.28);
        border-radius: 16px;
        padding: 22px 26px;
        margin-bottom: 18px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        background: linear-gradient(90deg, #f8fafc 0%, #7dd3fc 52%, #6ee7b7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 6px 0;
    }
    .hero-sub {
        color: #94a3b8;
        font-size: 0.92rem;
        margin: 0;
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
    }
    .tech-pill {
        background: rgba(56, 189, 248, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.32);
        color: #bae6fd;
        padding: 2px 10px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        font-family: 'JetBrains Mono', monospace;
    }

    /* Reconciliation Status Banners */
    .recon-ok {
        background: linear-gradient(90deg, rgba(6, 78, 59, 0.92) 0%, rgba(4, 120, 87, 0.78) 100%);
        color: #ecfdf5;
        padding: 13px 20px;
        border-radius: 12px;
        border: 1px solid rgba(52, 211, 153, 0.55);
        box-shadow: 0 0 22px rgba(16, 185, 129, 0.22);
        font-weight: 700;
        font-size: 0.94rem;
        letter-spacing: 0.02em;
        margin-bottom: 18px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .recon-fail {
        background: linear-gradient(90deg, rgba(127, 29, 29, 0.95) 0%, rgba(185, 28, 28, 0.85) 100%);
        color: #fef2f2;
        padding: 13px 20px;
        border-radius: 12px;
        border: 1px solid rgba(248, 113, 113, 0.65);
        box-shadow: 0 0 22px rgba(239, 68, 68, 0.28);
        font-weight: 700;
        margin-bottom: 18px;
    }

    /* Custom Color-Coded KPI Cards */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 14px;
        margin-bottom: 22px;
    }
    @media (max-width: 1100px) {
        .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    .kpi-card {
        background: rgba(15, 23, 42, 0.78);
        backdrop-filter: blur(10px);
        border-radius: 14px;
        padding: 16px 18px;
        border: 1px solid rgba(148, 163, 184, 0.16);
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.28);
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
    }
    .kpi-blue   { border-top: 3px solid #38bdf8; }
    .kpi-green  { border-top: 3px solid #10b981; }
    .kpi-red    { border-top: 3px solid #f43f5e; }
    .kpi-indigo { border-top: 3px solid #818cf8; }
    .kpi-amber  { border-top: 3px solid #f59e0b; }

    .kpi-label {
        color: #94a3b8;
        font-size: 0.76rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 8px;
    }
    .kpi-val {
        font-size: 1.52rem;
        font-weight: 800;
        color: #f8fafc;
        font-family: 'JetBrains Mono', monospace;
        line-height: 1.15;
    }
    .kpi-sub {
        margin-top: 8px;
        font-size: 0.76rem;
        font-weight: 600;
        display: inline-block;
        padding: 2px 9px;
        border-radius: 999px;
    }
    .pill-blue   { background: rgba(56, 189, 248, 0.14); color: #7dd3fc; }
    .pill-green  { background: rgba(16, 185, 129, 0.16); color: #6ee7b7; }
    .pill-red    { background: rgba(244, 63, 94, 0.16);  color: #fda4af; }
    .pill-indigo { background: rgba(129, 140, 248, 0.16); color: #c7d2fe; }
    .pill-amber  { background: rgba(245, 158, 11, 0.16); color: #fcd34d; }

    /* Styled Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(15, 23, 42, 0.65);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.14);
        margin-bottom: 14px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
        color: #94a3b8;
        font-weight: 600;
        border: none;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%) !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35);
    }

    /* Section Headers */
    .sec-title {
        font-size: 1.08rem;
        font-weight: 700;
        color: #f1f5f9;
        margin: 8px 0 12px 0;
        padding-left: 10px;
        border-left: 3px solid #38bdf8;
    }

    /* CRT 3270 Terminal */
    .crt-terminal {
        background: radial-gradient(circle at 50% 45%, #0c1f10 0%, #040b06 100%);
        color: #39ff14;
        font-family: 'JetBrains Mono', 'Courier New', monospace;
        font-size: 13.5px;
        line-height: 1.48;
        padding: 20px 24px;
        border-radius: 12px;
        border: 2px solid #16a34a;
        box-shadow: 0 0 28px rgba(57, 255, 20, 0.18), inset 0 0 40px rgba(0, 0, 0, 0.65);
        white-space: pre;
        overflow-x: auto;
        text-shadow: 0 0 6px rgba(57, 255, 20, 0.45);
    }

    /* Sidebar badge */
    .sb-card {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 10px;
        padding: 12px 14px;
        font-size: 0.82rem;
        line-height: 1.55;
        color: #cbd5e1;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def load_tables():
    with get_conn(DEFAULT_DB_PATH) as conn:
        audit_df = pd.read_sql_query("SELECT * FROM TB_EOD_AUDIT_LOG ORDER BY RUN_DATE DESC", conn)
        exc_df = pd.read_sql_query("SELECT * FROM TB_EXCEPTIONS ORDER BY EXC_ID ASC", conn)
        acct_df = pd.read_sql_query("SELECT * FROM TB_ACCOUNTS ORDER BY ACCT_ID ASC", conn)
        stg_df = pd.read_sql_query("SELECT * FROM TB_TXN_STAGING ORDER BY SEQ_NO ASC", conn)
    return audit_df, exc_df, acct_df, stg_df


def read_repo_file(rel_path: str) -> str:
    full = os.path.join(ROOT_DIR, rel_path)
    if not os.path.exists(full):
        return f"File not found: {rel_path}"
    with open(full, "r", encoding="utf-8") as f:
        return f.read()


def format_inr(val: object) -> str:
    d = dec(val)
    sign = "-" if d < 0 else ""
    return f"{sign}₹{abs(d):,.2f}"


def style_status_cell(val: str) -> str:
    if val in ("OPEN", "O", "ACTIVE"):
        return "background-color: rgba(245, 158, 11, 0.22); color: #fcd34d; font-weight: 700;"
    if val in ("APPROVED", "A", "S", "Posted"):
        return "background-color: rgba(16, 185, 129, 0.22); color: #6ee7b7; font-weight: 700;"
    if val in ("REJECTED", "R", "FROZEN", "DORMANT", "ERR-103"):
        return "background-color: rgba(244, 63, 94, 0.22); color: #fda4af; font-weight: 700;"
    return ""


def style_err_cell(val: str) -> str:
    palette = {
        "ERR-101": "background-color: rgba(245, 158, 11, 0.22); color: #fde68a; font-weight: 700;",
        "ERR-102": "background-color: rgba(168, 85, 247, 0.22); color: #d8b4fe; font-weight: 700;",
        "ERR-103": "background-color: rgba(244, 63, 94, 0.22);  color: #fda4af; font-weight: 700;",
        "ERR-104": "background-color: rgba(14, 165, 233, 0.22); color: #7dd3fc; font-weight: 700;",
        "ERR-105": "background-color: rgba(236, 72, 153, 0.22); color: #f9a8d4; font-weight: 700;",
    }
    return palette.get(val, "")


# ---------------------------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚡ Mainframe Ops Controls")
    teller_id = st.text_input("Active Teller ID (EIBUSERID)", value="TLR042", max_chars=8).upper()
    st.caption("Stamped into `OVERRIDE_BY` on every CICS **EOD1** approval or rejection.")
    st.divider()
    if st.button("🔄 Reset & Re-Run EOD Batch", width="stretch", type="primary"):
        summary = run_eod_batch(reset_first=True)
        st.session_state["cics_screen"] = None
        st.success(f"Batch `{summary['batch_run_id']}` completed (RC={summary['return_code']})")
        st.rerun()

# ---------------------------------------------------------------------------
# LOAD DATA & HERO HEADER
# ---------------------------------------------------------------------------
audit_df, exc_df, acct_df, stg_df = load_tables()
latest = audit_df.iloc[0]
opening = dec(latest["OPENING_BAL"])
credits = dec(latest["TOTAL_CREDITS"])
debits = dec(latest["TOTAL_DEBITS"])
fees = dec(latest["FEES_CHARGED"])
ovr_adj = dec(latest["OVERRIDE_ADJ"])
closing = dec(latest["CLOSING_BAL"])
variance = dec(latest["VARIANCE_AMT"])

open_exc_cnt = int((exc_df["EXC_STATUS"] == "O").sum())
app_exc_cnt = int((exc_df["EXC_STATUS"] == "A").sum())
rej_exc_cnt = int((exc_df["EXC_STATUS"] == "R").sum())

st.markdown(
    """
    <div class='hero-header'>
      <div class='hero-title'>Core Banking Online &amp; EOD Batch Reconciliation Suite</div>
      <div class='hero-sub'>
        <span class='tech-pill'>COBOL EODBATCH</span>
        <span class='tech-pill'>CICS 3270 (EOD1)</span>
        <span class='tech-pill'>IBM DB2 LEDGER</span>
        <span class='tech-pill'>ZERO-VARIANCE CONTROL TOWER</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if variance == dec("0.00"):
    st.markdown(
        f"<div class='recon-ok'>"
        f"<span>✅ RECONCILED &nbsp;|&nbsp; BATCH {latest['BATCH_RUN_ID']} &nbsp;|&nbsp; RETURN CODE: {latest['RETURN_CODE']}</span>"
        f"<span>LEDGER VARIANCE: ₹0.00 &nbsp;|&nbsp; OPEN EXCEPTIONS: {open_exc_cnt} / {len(exc_df)}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        f"<div class='recon-fail'>⚠️ VARIANCE BREACH — {format_inr(variance)} | "
        f"IMMEDIATE AUDIT ESCALATION REQUIRED</div>",
        unsafe_allow_html=True,
    )

# Color-coded KPI Row
st.markdown(
    f"""
    <div class='kpi-grid'>
      <div class='kpi-card kpi-blue'>
        <div class='kpi-label'>Opening Ledger</div>
        <div class='kpi-val'>{format_inr(opening)}</div>
        <span class='kpi-sub pill-blue'>{len(acct_df)} Master Accounts</span>
      </div>
      <div class='kpi-card kpi-green'>
        <div class='kpi-label'>Total Credits (+)</div>
        <div class='kpi-val'>{format_inr(credits)}</div>
        <span class='kpi-sub pill-green'>Inflow Posted</span>
      </div>
      <div class='kpi-card kpi-red'>
        <div class='kpi-label'>Total Debits (−)</div>
        <div class='kpi-val'>{format_inr(debits)}</div>
        <span class='kpi-sub pill-red'>Outflow Posted</span>
      </div>
      <div class='kpi-card kpi-indigo'>
        <div class='kpi-label'>Closing Ledger</div>
        <div class='kpi-val'>{format_inr(closing)}</div>
        <span class='kpi-sub pill-indigo'>Fees −{format_inr(fees)} | Ovr {format_inr(ovr_adj)}</span>
      </div>
      <div class='kpi-card kpi-amber'>
        <div class='kpi-label'>EOD Variance</div>
        <div class='kpi-val'>{format_inr(variance)}</div>
        <span class='kpi-sub pill-amber'>{open_exc_cnt} Open · {app_exc_cnt} Appr · {rej_exc_cnt} Rej</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# MAIN TABS
# ---------------------------------------------------------------------------
tab_recon, tab_cics, tab_pareto, tab_ba = st.tabs([
    "📊 Reconciliation Control Tower",
    "🖥️ CICS 3270 Terminal (EOD1)",
    "🎯 Exception Pareto & Accounts",
    "📘 BA Artifacts & Source",
])

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(15,23,42,0.55)",
    font=dict(color="#e2e8f0", family="Inter, sans-serif"),
    xaxis=dict(gridcolor="rgba(148,163,184,0.12)"),
    yaxis=dict(gridcolor="rgba(148,163,184,0.12)"),
)

with tab_recon:
    col_wf, col_tbl = st.columns([1.3, 1])

    with col_wf:
        st.markdown("<div class='sec-title'>Opening-to-Closing Ledger Waterfall (INR)</div>", unsafe_allow_html=True)
        fig_wf = go.Figure(
            go.Waterfall(
                name="Ledger Flow",
                orientation="v",
                measure=["absolute", "relative", "relative", "relative", "relative", "total"],
                x=["Opening", "Credits (+)", "Debits (−)", "Min Bal Fees", "CICS Overrides", "Closing"],
                y=[float(opening), float(credits), float(-debits), float(-fees), float(ovr_adj), float(closing)],
                text=[
                    format_inr(opening), format_inr(credits), format_inr(-debits),
                    format_inr(-fees), format_inr(ovr_adj), format_inr(closing),
                ],
                textposition="outside",
                textfont=dict(color="#f8fafc", size=11),
                increasing={"marker": {"color": "#10b981"}},
                decreasing={"marker": {"color": "#f43f5e"}},
                totals={"marker": {"color": "#38bdf8"}},
                connector={"line": {"color": "rgba(148,163,184,0.45)", "width": 1.5, "dash": "dot"}},
            )
        )
        fig_wf.update_layout(**CHART_LAYOUT, height=365, margin=dict(l=20, r=20, t=28, b=20), showlegend=False)
        st.plotly_chart(fig_wf, width="stretch")

    with col_tbl:
        st.markdown("<div class='sec-title'>Batch Control-Total Sign-Off</div>", unsafe_allow_html=True)
        ctrl_df = pd.DataFrame([
            {"Check Line": "Opening Master Balance (TB_ACCOUNTS)", "Amount (INR)": format_inr(opening)},
            {"Check Line": "(+) Valid Credits Posted", "Amount (INR)": format_inr(credits)},
            {"Check Line": "(−) Valid Debits Posted", "Amount (INR)": format_inr(debits)},
            {"Check Line": "(−) Savings Min-Balance Fees (R-04)", "Amount (INR)": format_inr(fees)},
            {"Check Line": "(±) CICS EOD1 Override Adjustments", "Amount (INR)": format_inr(ovr_adj)},
            {"Check Line": "(=) Expected Closing Balance", "Amount (INR)": format_inr(opening + credits - debits - fees + ovr_adj)},
            {"Check Line": "Actual DB2 Closing Balance", "Amount (INR)": format_inr(closing)},
            {"Check Line": "Net Reconciliation Variance", "Amount (INR)": format_inr(variance)},
        ])
        st.dataframe(ctrl_df, width="stretch", hide_index=True, height=320)

    c_ch, c_pie = st.columns([1.4, 1])
    with c_ch:
        st.markdown("<div class='sec-title'>Channel Posting & Exception Mix</div>", unsafe_allow_html=True)
        stg_view = stg_df.copy()
        stg_view["Status"] = stg_view["PROC_STATUS"].map({"S": "Posted", "E": "Exception"})
        ch_pivot = stg_view.pivot_table(
            index="CHANNEL", columns="Status", values="SEQ_NO", aggfunc="count", fill_value=0
        ).reset_index()
        for col in ("Posted", "Exception"):
            if col not in ch_pivot.columns:
                ch_pivot[col] = 0
        fig_ch = go.Figure()
        fig_ch.add_trace(go.Bar(name="Posted", x=ch_pivot["CHANNEL"], y=ch_pivot["Posted"], marker_color="#10b981"))
        fig_ch.add_trace(go.Bar(name="Exception", x=ch_pivot["CHANNEL"], y=ch_pivot["Exception"], marker_color="#f59e0b"))
        fig_ch.update_layout(
            **CHART_LAYOUT, barmode="stack", height=300,
            margin=dict(l=20, r=20, t=24, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        )
        st.plotly_chart(fig_ch, width="stretch")

    with c_pie:
        st.markdown("<div class='sec-title'>Exception Resolution Split</div>", unsafe_allow_html=True)
        res_labels = ["Open", "Approved", "Rejected"]
        res_vals = [open_exc_cnt, app_exc_cnt, rej_exc_cnt]
        fig_donut = go.Figure(
            go.Pie(
                labels=res_labels,
                values=res_vals,
                hole=0.62,
                marker=dict(colors=["#f59e0b", "#10b981", "#f43f5e"], line=dict(color="#090e1d", width=2)),
                textfont=dict(color="#f8fafc", size=12),
            )
        )
        fig_donut.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e2e8f0"),
            height=300,
            margin=dict(l=10, r=10, t=24, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=-0.05, x=0.18),
        )
        st.plotly_chart(fig_donut, width="stretch")

    st.markdown("<div class='sec-title'>DB2 Audit Log (TB_EOD_AUDIT_LOG)</div>", unsafe_allow_html=True)
    st.dataframe(audit_df, width="stretch", hide_index=True)

with tab_cics:
    st.markdown("<div class='sec-title'>Simulated IBM 3270 Green-Screen Terminal — Transaction EOD1</div>", unsafe_allow_html=True)
    st.caption(
        "Mirrors `bms/EODINQ.bms` + `cobol/CICSINQ.cbl` pseudo-conversational logic. "
        "**Policy Rule R-07:** Only `ERR-101` (Insufficient Funds) may be overridden (`A`) to debit the account under `SYNCPOINT`; "
        "`ERR-102`–`ERR-105` are policy-blocked and rolled back."
    )

    open_refs = exc_df[exc_df["EXC_STATUS"] == "O"]["TXN_REF_ID"].tolist()
    if "cics_ref_input" not in st.session_state:
        st.session_state["cics_ref_input"] = open_refs[0] if open_refs else exc_df["TXN_REF_ID"].iloc[0]
    if "cics_screen" not in st.session_state or st.session_state["cics_screen"] is None:
        st.session_state["cics_screen"] = {
            "txn_ref": st.session_state["cics_ref_input"],
            "acct_id": "", "cust_name": "", "err_code": "", "err_desc": "",
            "txn_amt": "", "curr_bal": "", "exc_status": "", "override_by": "",
            "sqlcode": 0,
            "message": "ENTER TXN REF ID AND ACTION (I=INQ, A=APP, R=REJ). PRESS ENTER.",
        }

    if open_refs:
        st.markdown("**Quick-Pick Open Exceptions:**")
        q_cols = st.columns(min(5, len(open_refs)))
        for idx, ref in enumerate(open_refs[:5]):
            ec = exc_df[exc_df["TXN_REF_ID"] == ref].iloc[0]["ERR_CODE"]
            if q_cols[idx].button(f"{ref[-6:]} ({ec})", key=f"qp_{ref}", width="stretch"):
                st.session_state["cics_ref_input"] = ref
                st.session_state["cics_screen"] = cics_eod1_transaction("I", ref, teller_id)
                st.rerun()

    c_inp1, c_inp2, c_inp3 = st.columns([1.4, 1.0, 2.0])
    with c_inp1:
        txn_ref_val = st.text_input("TXN REF ID (POS 4,23)", value=st.session_state["cics_ref_input"], max_chars=14)
    with c_inp2:
        action_val = st.selectbox("ACTION (POS 5,23)", ["I - Inquire", "A - Approve Override", "R - Reject"])
    with c_inp3:
        note_val = st.text_input("Supervisor Audit Note (Optional)", value="")

    b1, b2, b3 = st.columns([1, 1, 1])
    act_code = action_val[0]
    if b1.button("⏎ ENTER (Execute EOD1)", type="primary", width="stretch"):
        st.session_state["cics_ref_input"] = txn_ref_val
        st.session_state["cics_screen"] = cics_eod1_transaction(act_code, txn_ref_val, teller_id, note_val)
        st.rerun()
    if b2.button("⏭ PF8 (Next Open Exception)", width="stretch"):
        nxt = get_next_open_exception(st.session_state["cics_ref_input"])
        if nxt:
            st.session_state["cics_ref_input"] = nxt
            st.session_state["cics_screen"] = cics_eod1_transaction("I", nxt, teller_id)
        else:
            st.session_state["cics_screen"]["message"] = "ALL EXCEPTIONS RESOLVED - QUEUE EMPTY."
        st.rerun()
    if b3.button("🧹 PF3 (Clear Screen)", width="stretch"):
        st.session_state["cics_screen"] = {
            "txn_ref": "", "acct_id": "", "cust_name": "", "err_code": "", "err_desc": "",
            "txn_amt": "", "curr_bal": "", "exc_status": "", "override_by": "",
            "sqlcode": 0, "message": "SESSION RESET - ENTER TXN REF ID AND ACTION (I/A/R).",
        }
        st.rerun()

    scr = st.session_state["cics_screen"]
    crt_lines = [
        f" TRAN: EOD1       CORE BANKING - EOD EXCEPTION INQUIRY (DB2)     MAP: EODMAP  ",
        f" ============================================================================ ",
        f"                                                                              ",
        f" TXN REF ID        : {scr['txn_ref']:<14s}   (E.G., TXN20261222051)             ",
        f" ACTION (I/A/R)    : {act_code:<1s}                I=INQUIRE  A=APPROVE  R=REJECT       ",
        f"                                                                              ",
        f" ---------------------- EXCEPTION RECORD (DB2) ------------------------------ ",
        f" ACCOUNT ID        : {scr['acct_id']:<12s}                                             ",
        f" CUSTOMER NAME     : {scr['cust_name']:<35s}                      ",
        f" EXCEPTION CODE    : {scr['err_code']:<7s}  {scr['err_desc']:<44s}   ",
        f" TXN AMOUNT (INR)  : {scr['txn_amt']:<18s}                                       ",
        f" CURRENT ACCT BAL  : {scr['curr_bal']:<18s}                                       ",
        f" EXCEPTION STATUS  : {scr['exc_status']:<12s}                                             ",
        f" LAST OVERRIDE BY  : {scr['override_by']:<8s}                                                 ",
        f" DB2 SQLCODE       : {str(scr['sqlcode']):<6s}                                                   ",
        f" ---------------------------------------------------------------------------- ",
        f" {scr['message']:<74s}  ",
        f"                                                                              ",
        f" ENTER=PROCESS     PF3=CLEAR     PF8=NEXT OPEN EXC     TERM=LU3270-BLR01      ",
    ]
    st.markdown(f"<div class='crt-terminal'>{html.escape(chr(10).join(crt_lines))}</div>", unsafe_allow_html=True)

    st.markdown("<div class='sec-title' style='margin-top:18px;'>Live Override Audit Trail</div>", unsafe_allow_html=True)
    resolved_df = exc_df[exc_df["EXC_STATUS"] != "O"].copy()
    if resolved_df.empty:
        st.info("No exceptions overridden or rejected yet. Pick an exception above and execute `A` or `R`.")
    else:
        resolved_df["STATUS"] = resolved_df["EXC_STATUS"].map(STATUS_LABELS)
        cols = ["EXC_ID", "TXN_REF_ID", "ACCT_ID", "ERR_CODE", "TXN_AMOUNT", "STATUS", "OVERRIDE_BY", "OVERRIDE_NOTE", "OVERRIDE_TS"]
        styled_res = resolved_df[cols].style.map(style_status_cell, subset=["STATUS"]).map(style_err_cell, subset=["ERR_CODE"])
        st.dataframe(styled_res, width="stretch", hide_index=True)

with tab_pareto:
    st.markdown("<div class='sec-title'>Pareto Root-Cause Analysis by Exception Code</div>", unsafe_allow_html=True)
    pareto_df = exc_df.copy()
    pareto_df["AMT_DEC"] = pareto_df["TXN_AMOUNT"].apply(lambda x: float(dec(x)))
    err_labels = {
        "ERR-101": "Insufficient Funds for Debit",
        "ERR-102": "Duplicate Transaction Reference ID",
        "ERR-103": "Frozen / Dormant Account Blocked",
        "ERR-104": "Invalid / Negative Amount",
        "ERR-105": "Account Not Found in Master Ledger",
    }
    grp = (
        pareto_df.groupby("ERR_CODE", as_index=False)
        .agg(COUNT=("EXC_ID", "count"), EXPOSURE_INR=("AMT_DEC", "sum"))
        .sort_values(by=["COUNT", "EXPOSURE_INR"], ascending=False)
    )
    grp["ERR_DESC"] = grp["ERR_CODE"].map(err_labels).fillna("Other Exception")
    grp = grp[["ERR_CODE", "ERR_DESC", "COUNT", "EXPOSURE_INR"]]
    grp["CUM_PCT"] = (grp["COUNT"].cumsum() / grp["COUNT"].sum() * 100).round(1)

    bar_colors = {"ERR-101": "#f59e0b", "ERR-102": "#a855f7", "ERR-103": "#f43f5e", "ERR-104": "#0ea5e9", "ERR-105": "#ec4899"}
    fig_p = go.Figure()
    fig_p.add_trace(
        go.Bar(
            x=grp["ERR_CODE"], y=grp["COUNT"], name="Exception Count",
            marker_color=[bar_colors.get(c, "#38bdf8") for c in grp["ERR_CODE"]],
            text=grp["COUNT"], textposition="outside",
        )
    )
    fig_p.add_trace(
        go.Scatter(
            x=grp["ERR_CODE"], y=grp["CUM_PCT"], name="Cumulative %",
            yaxis="y2", mode="lines+markers", line=dict(color="#38bdf8", width=3),
            marker=dict(size=8, color="#e0f2fe"),
        )
    )
    fig_p.update_layout(
        **CHART_LAYOUT,
        height=345,
        margin=dict(l=20, r=40, t=24, b=20),
        yaxis2=dict(title="Cumulative %", overlaying="y", side="right", range=[0, 110], showgrid=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
    )
    st.plotly_chart(fig_p, width="stretch")
    st.dataframe(grp.style.map(style_err_cell, subset=["ERR_CODE"]), width="stretch", hide_index=True)

    st.markdown("<div class='sec-title'>Filterable Exception Queue (TB_EXCEPTIONS)</div>", unsafe_allow_html=True)
    fc1, fc2 = st.columns(2)
    sel_status = fc1.multiselect("Filter Status", ["OPEN", "APPROVED", "REJECTED"], default=["OPEN", "APPROVED", "REJECTED"])
    sel_codes = fc2.multiselect("Filter Error Code", sorted(exc_df["ERR_CODE"].unique().tolist()), default=sorted(exc_df["ERR_CODE"].unique().tolist()))

    disp_exc = exc_df.copy()
    disp_exc["STATUS"] = disp_exc["EXC_STATUS"].map(STATUS_LABELS)
    disp_exc = disp_exc[disp_exc["STATUS"].isin(sel_status) & disp_exc["ERR_CODE"].isin(sel_codes)]
    styled_exc = disp_exc.style.map(style_status_cell, subset=["STATUS"]).map(style_err_cell, subset=["ERR_CODE"])
    st.dataframe(styled_exc, width="stretch", hide_index=True)
    st.download_button(
        "⬇️ Download Filtered Exceptions (CSV)",
        disp_exc.to_csv(index=False).encode("utf-8"),
        file_name="eod_exceptions_export.csv",
        mime="text/csv",
    )

    st.markdown("<div class='sec-title'>Live Master Account Ledger (TB_ACCOUNTS)</div>", unsafe_allow_html=True)
    st.dataframe(acct_df.style.map(style_status_cell, subset=["ACCT_STATUS"]), width="stretch", hide_index=True)

with tab_ba:
    sub_brd, sub_lin, sub_uat, sub_scr, sub_src = st.tabs([
        "BRD & Rules Catalog",
        "Data Lineage Matrix",
        "UAT Test Matrix",
        "CICS 3270 Spec",
        "Mainframe Source Code",
    ])
    with sub_brd:
        st.markdown(read_repo_file("docs/BRD_Core_Banking_EOD.md"))
    with sub_lin:
        st.markdown(read_repo_file("docs/Data_Lineage_Matrix.md"))
    with sub_uat:
        st.markdown(read_repo_file("docs/UAT_Test_Cases.md"))
    with sub_scr:
        st.markdown(read_repo_file("docs/CICS_3270_Screen_Spec.md"))
    with sub_src:
        src_choice = st.selectbox(
            "Select Mainframe / DB2 Artifact",
            [
                "sql/db2_schema.sql",
                "sql/db2_queries.sql",
                "cobol/TXNFEED.cpy",
                "cobol/ACCTMST.cpy",
                "cobol/eod_batch.cbl",
                "bms/EODINQ.bms",
                "cobol/CICSINQ.cbl",
                "jcl/EODRUN.jcl",
            ],
        )
        lang_map = {".sql": "sql", ".cbl": "cobol", ".cpy": "cobol", ".bms": "text", ".jcl": "text"}
        ext = os.path.splitext(src_choice)[1]
        st.code(read_repo_file(src_choice), language=lang_map.get(ext, "text"))