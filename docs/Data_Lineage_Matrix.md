# Business Requirements Document (BRD) — Core Banking EOD Reconciliation

## 1. Objective
Automate nightly End-of-Day (EOD) transaction posting, enforce banking validation controls, isolate exceptions for supervisor review via CICS 3270 (EOD1), and guarantee zero-variance ledger reconciliation (₹0.00).

## 2. Business Rules Catalog
| Rule ID | Category | Rule Description | Error Code / Action |
| :--- | :--- | :--- | :--- |
| **R-01** | Balance Validation | Debit amount cannot exceed account CURRENT_BAL. | ERR-101 (Insufficient Funds) |
| **R-02** | Idempotency | TXN_REF_ID must be unique within the daily batch feed. | ERR-102 (Duplicate Reference) |
| **R-03** | Account Status | Accounts marked FROZEN or DORMANT block all debits/credits. | ERR-103 (Status Blocked) |
| **R-04** | Fee Engine | Active SAVINGS accounts below ₹10,000.00 closing balance incur a ₹250.00 fee. | Auto-debit FEES_CHARGED |
| **R-05** | Data Integrity | Transaction amounts must be strictly positive (> 0.00). | ERR-104 (Invalid Amount) |
| **R-06** | Referential Integrity | ACCT_ID must exist in TB_ACCOUNTS. | ERR-105 (Account Not Found) |
| **R-07** | Override Governance | Only ERR-101 may be overridden (A) in CICS EOD1 under SYNCPOINT. | Policy Block (SQLCODE -999) |

## 3. Reconciliation Formula
Closing Balance = Opening Balance + Total Credits - Total Debits - Fees Charged ± Override Adjustments
"@ | Set-Content -Path "docs\BRD_Core_Banking_EOD.md" -Encoding UTF8

# 2. Data Lineage Matrix
@"
# Data Lineage Matrix — Core Banking EOD Suite

| Source Field | Source Artifact | Transformation / Rule | Target Table.Column |
| :--- | :--- | :--- | :--- |
| TXN_REF_ID | Daily Feed (TXNFEED) | Duplicate check (Rule R-02) | TB_TXN_STAGING.TXN_REF_ID / TB_EXCEPTIONS.TXN_REF_ID |
| ACCT_ID | Daily Feed (TXNFEED) | FK Lookup vs Master Ledger (Rule R-06) | TB_TXN_STAGING.ACCT_ID |
| TXN_AMOUNT | Daily Feed (TXNFEED) | Decimal(15,2) / ROUND_HALF_UP (Rule R-05) | TB_ACCOUNTS.CURRENT_BAL |
| ACCT_STATUS | TB_ACCOUNTS | Block FROZEN/DORMANT (Rule R-03) | TB_EXCEPTIONS.ERR_CODE |
| CURRENT_BAL | TB_ACCOUNTS | Closing balance < ₹10,000 fee check (Rule R-04) | TB_EOD_AUDIT_LOG.FEES_CHARGED |
| OVERRIDE_BY | CICS EIBUSERID | Audit stamp on A or R action (Rule R-07) | TB_EXCEPTIONS.OVERRIDE_BY |
