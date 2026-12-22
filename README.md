# 🏦 Core Banking Online & EOD Batch Reconciliation Suite

[![Live App](https://img.shields.io/badge/Live_Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://core-banking-cobol-cics-db2-r9cyfnbfxtcf6hebcgjd6n.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![COBOL](https://img.shields.io/badge/Mainframe-COBOL%20%7C%20CICS%20%7C%20DB2-0052CC?style=for-the-badge)](#architecture--project-structure)
[![Plotly](https://img.shields.io/badge/Visuals-Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com/)

A mainframe-inspired **Core Banking reconciliation control tower** pairing **COBOL End-of-Day (EOD) batch processing** with a **simulated IBM CICS 3270 green-screen terminal (`EOD1`)**, a **DB2-style relational ledger** (SQLite runtime with `Decimal(15,2)` / `ROUND_HALF_UP` precision), and an interactive **Streamlit + Plotly** executive dashboard.

---

## ✨ Key Features

- **📊 Reconciliation Control Tower:** Live opening-to-closing ledger waterfall (INR), batch control-total sign-off, channel posting & exception mix, and exception resolution donut chart.
- **🖥️ Simulated IBM CICS 3270 Terminal (`EOD1`):** Pseudo-conversational inquiry (`I`), override approval (`A`), and rejection (`R`) workflow mirroring BMS map `EODMAP` with `PF3` (Clear) and `PF8` (Next Open Exception).
- **🛡️ Policy Gate Enforcement (Rule R-07):** Only `ERR-101` (Insufficient Funds) may be overridden under `SYNCPOINT`; `ERR-102` through `ERR-105` are policy-blocked (`SQLCODE -999`) and rolled back.
- **🎯 Pareto Root-Cause Analytics:** Exception frequency and exposure analysis by error code with interactive status/code filters and CSV export.
- **📘 Built-In BA Artifacts:** Embedded Business Requirements Document (BRD), Data Lineage Matrix, UAT Test Matrix, CICS 3270 Screen Spec, and mainframe source code viewer.
- **⚡ Auto Keep-Alive:** Includes a daily GitHub Actions cron workflow to keep the Streamlit Community Cloud instance warm.

---

## 🧮 Business Rules & Exception Codes

| Rule ID | Category | Rule Description | Error Code / Action |
| :--- | :--- | :--- | :--- |
| **R-01** | Balance Validation | Debit amount cannot exceed account `CURRENT_BAL` | `ERR-101` — Insufficient Funds |
| **R-02** | Idempotency | `TXN_REF_ID` must be unique within the daily batch feed | `ERR-102` — Duplicate Reference |
| **R-03** | Account Status | Accounts marked `FROZEN` or `DORMANT` block all activity | `ERR-103` — Status Blocked |
| **R-04** | Fee Engine | Active `SAVINGS` accounts below ₹10,000.00 incur a ₹250.00 fee | Auto-debit `FEES_CHARGED` |
| **R-05** | Data Integrity | Transaction amounts must be strictly positive (`> 0.00`) | `ERR-104` — Invalid Amount |
| **R-06** | Referential Integrity | `ACCT_ID` must exist in `TB_ACCOUNTS` | `ERR-105` — Account Not Found |
| **R-07** | Override Governance | Only `ERR-101` may be overridden (`A`) in CICS `EOD1` | `SQLCODE -999` Policy Block |

**Reconciliation Formula:**
`Closing Balance = Opening Balance + Total Credits − Total Debits − Fees Charged ± Override Adjustments`

---

## 🏗️ Architecture & Project Structure

```text
core-banking-cobol-cics-db2/
├── .github/workflows/
│   └── keep_alive.yml           # Daily ping to prevent Streamlit Cloud sleep
├── cobol/
│   └── eod_batch.cbl            # Nightly COBOL EOD batch processor
├── docs/
│   ├── BRD_Core_Banking_EOD.md  # Business Requirements & Rules Catalog
│   ├── CICS_3270_Screen_Spec.md # EODMAP (TRAN: EOD1) screen spec
│   ├── Data_Lineage_Matrix.md   # Source-to-target field lineage
│   └── UAT_Test_Cases.md        # UAT test matrix
├── src/
│   ├── app.py                   # Streamlit + Plotly Control Tower & 3270 UI
│   └── db_engine.py             # SQLite/DB2-style engine & EOD batch simulator
├── requirements.txt
└── README.md