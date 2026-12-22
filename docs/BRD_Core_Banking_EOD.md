# Business Requirements Document (BRD) — Core Banking EOD Reconciliation

## 1. Objective
Automate nightly End-of-Day (EOD) transaction posting, enforce banking validation controls, isolate exceptions for supervisor review via CICS 3270 (`EOD1`), and guarantee zero-variance ledger reconciliation (`₹0.00`).

## 2. Business Rules Catalog
| Rule ID | Category | Rule Description | Error Code / Action |
| :--- | :--- | :--- | :--- |
| **R-01** | Balance Validation | Debit amount cannot exceed account `CURRENT_BAL`. | `ERR-101` (Insufficient Funds) |
| **R-02** | Idempotency | `TXN_REF_ID` must be unique within the daily batch feed. | `ERR-102` (Duplicate Reference) |
| **R-03** | Account Status | Accounts marked `FROZEN` or `DORMANT` block all debits/credits. | `ERR-103` (Status Blocked) |
| **R-04** | Fee Engine | Active `SAVINGS` accounts below ₹10,000.00 closing balance incur a ₹250.00 fee. | Auto-debit `FEES_CHARGED` |
| **R-05** | Data Integrity | Transaction amounts must be strictly positive (`> 0.00`). | `ERR-104` (Invalid Amount) |
| **R-06** | Referential Integrity | `ACCT_ID` must exist in `TB_ACCOUNTS`. | `ERR-105` (Account Not Found) |
| **R-07** | Override Governance | Only `ERR-101` may be overridden (`A`) in CICS `EOD1` under `SYNCPOINT`. | Policy Block (`SQLCODE -999`) |

## 3. Reconciliation Formula
`Closing Balance = Opening Balance + Total Credits - Total Debits - Fees Charged ± Override Adjustments`