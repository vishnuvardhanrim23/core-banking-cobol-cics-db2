-- =====================================================================
-- CORE BANKING ONLINE & EOD BATCH RECONCILIATION SUITE
-- IBM DB2 DDL Schema (z/OS / LUW Compatible Syntax)
-- =====================================================================

CREATE TABLE TB_ACCOUNTS (
    ACCT_ID         CHAR(12)        NOT NULL PRIMARY KEY,
    CUST_NAME       VARCHAR(40)     NOT NULL,
    ACCT_TYPE       CHAR(3)         NOT NULL,  -- SAV = Savings, CUR = Current
    CURR_BALANCE    DECIMAL(15, 2)  NOT NULL DEFAULT 0.00,
    ACCT_STATUS     CHAR(1)         NOT NULL DEFAULT 'A', -- A=Active, F=Frozen, D=Dormant
    LAST_UPD_TS     TIMESTAMP       NOT NULL DEFAULT CURRENT TIMESTAMP
);

CREATE TABLE TB_TXN_STAGING (
    TXN_REF_ID      CHAR(14)        NOT NULL PRIMARY KEY,
    ACCT_ID         CHAR(12)        NOT NULL,
    TXN_TYPE        CHAR(2)         NOT NULL,  -- DR = Debit, CR = Credit
    TXN_AMOUNT      DECIMAL(15, 2)  NOT NULL,
    CHANNEL         CHAR(6)         NOT NULL,  -- UPI, NEFT, ATM, POS, BRANCH
    TXN_DATE        DATE            NOT NULL,
    PROC_STATUS     CHAR(1)         NOT NULL DEFAULT 'P', -- P=Pending, S=Success, E=Exception
    FOREIGN KEY (ACCT_ID) REFERENCES TB_ACCOUNTS (ACCT_ID)
);

CREATE TABLE TB_EXCEPTIONS (
    EXC_ID          INT             NOT NULL PRIMARY KEY,
    TXN_REF_ID      CHAR(14)        NOT NULL,
    ACCT_ID         CHAR(12)        NOT NULL,
    ERR_CODE        CHAR(7)         NOT NULL,  -- ERR-101, ERR-102, ERR-103
    ERR_DESC        VARCHAR(50)     NOT NULL,
    TXN_AMOUNT      DECIMAL(15, 2)  NOT NULL,
    EXC_STATUS      CHAR(1)         NOT NULL DEFAULT 'O', -- O=Open, A=Approved Override, R=Rejected
    OVERRIDE_BY     CHAR(8),
    OVERRIDE_TS     TIMESTAMP,
    FOREIGN KEY (TXN_REF_ID) REFERENCES TB_TXN_STAGING (TXN_REF_ID)
);

CREATE TABLE TB_EOD_AUDIT_LOG (
    BATCH_RUN_ID    CHAR(12)        NOT NULL PRIMARY KEY,
    RUN_DATE        DATE            NOT NULL,
    OPENING_BAL     DECIMAL(17, 2)  NOT NULL,
    TOTAL_CREDITS   DECIMAL(17, 2)  NOT NULL,
    TOTAL_DEBITS    DECIMAL(17, 2)  NOT NULL,
    CLOSING_BAL     DECIMAL(17, 2)  NOT NULL,
    VARIANCE_AMT    DECIMAL(15, 2)  NOT NULL,  -- Target: 0.00
    TOTAL_TXNS      INT             NOT NULL,
    EXC_COUNT       INT             NOT NULL
);

-- Seed Sample Accounts
INSERT INTO TB_ACCOUNTS (ACCT_ID, CUST_NAME, ACCT_TYPE, CURR_BALANCE, ACCT_STATUS) VALUES
('ACC000100001', 'Aarav Sharma',    'SAV',  25400.00, 'A'),
('ACC000100002', 'Priya Nair',      'SAV',   3200.00, 'A'),
('ACC000100003', 'Rohan Kulkarni',  'CUR', 142500.00, 'A'),
('ACC000100004', 'Meera Iyer',      'SAV',   8900.00, 'F'),
('ACC000100005', 'Vikram Desai',    'CUR',  61200.00, 'D');