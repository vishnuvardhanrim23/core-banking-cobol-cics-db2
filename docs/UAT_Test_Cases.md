# UAT Test Matrix — EOD Batch & CICS EOD1

| Test ID | Scenario | Input / Action | Expected Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **UAT-01** | Zero-Variance Batch Run | Run EOD batch on seeded feed | RC=0004, VARIANCE_AMT = ₹0.00, 15 exceptions logged | PASS |
| **UAT-02** | Min-Balance Fee Deduction | Active Savings < ₹10,000 (ACC100003, ACC100009) | ₹250.00 deducted each (₹500.00 total fees) | PASS |
| **UAT-03** | CICS Override (ERR-101) | TXN20261222051 + Action A | Balance debited, status=APPROVED, variance stays ₹0.00 | PASS |
| **UAT-04** | Policy Gate (ERR-102–105) | Any non-ERR-101 + Action A | SQLCODE -999, POLICY BLOCK (R-07), rollback | PASS |
| **UAT-05** | Reject Exception | Any open exception + Action R | Status=REJECTED, OVERRIDE_BY stamped, no ledger impact | PASS |
| **UAT-06** | Duplicate Reference | TXN20261222001 submitted twice | Flagged as ERR-102, excluded from posting | PASS |
