import os
import sqlite3
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DB_PATH = os.path.join(ROOT_DIR, "data", "core_banking.db")

STATUS_LABELS = {
    "O": "OPEN",
    "A": "APPROVED",
    "R": "REJECTED",
}

ERR_DESC = {
    "ERR-101": "Insufficient Funds for Debit",
    "ERR-102": "Duplicate Transaction Reference ID",
    "ERR-103": "Frozen / Dormant Account Blocked",
    "ERR-104": "Invalid / Negative Amount",
    "ERR-105": "Account Not Found in Master Ledger",
}


def dec(val) -> Decimal:
    return Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_conn(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def _init_schema(conn: sqlite3.Connection):
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS TB_ACCOUNTS (
            ACCT_ID TEXT PRIMARY KEY,
            CUST_NAME TEXT NOT NULL,
            ACCT_TYPE TEXT NOT NULL,
            ACCT_STATUS TEXT NOT NULL,
            OPENING_BAL TEXT NOT NULL,
            CURRENT_BAL TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS TB_TXN_STAGING (
            SEQ_NO INTEGER PRIMARY KEY AUTOINCREMENT,
            TXN_REF_ID TEXT NOT NULL,
            ACCT_ID TEXT NOT NULL,
            CHANNEL TEXT NOT NULL,
            TXN_TYPE TEXT NOT NULL,
            TXN_AMOUNT TEXT NOT NULL,
            PROC_STATUS TEXT NOT NULL,
            ERR_CODE TEXT
        );

        CREATE TABLE IF NOT EXISTS TB_EXCEPTIONS (
            EXC_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            TXN_REF_ID TEXT NOT NULL UNIQUE,
            ACCT_ID TEXT NOT NULL,
            ERR_CODE TEXT NOT NULL,
            ERR_DESC TEXT NOT NULL,
            TXN_AMOUNT TEXT NOT NULL,
            EXC_STATUS TEXT NOT NULL,
            OVERRIDE_BY TEXT,
            OVERRIDE_NOTE TEXT,
            OVERRIDE_TS TEXT
        );

        CREATE TABLE IF NOT EXISTS TB_EOD_AUDIT_LOG (
            BATCH_RUN_ID TEXT PRIMARY KEY,
            RUN_DATE TEXT NOT NULL,
            OPENING_BAL TEXT NOT NULL,
            TOTAL_CREDITS TEXT NOT NULL,
            TOTAL_DEBITS TEXT NOT NULL,
            FEES_CHARGED TEXT NOT NULL,
            OVERRIDE_ADJ TEXT NOT NULL,
            CLOSING_BAL TEXT NOT NULL,
            VARIANCE_AMT TEXT NOT NULL,
            RETURN_CODE TEXT NOT NULL
        );
        """
    )


def _seed_accounts():
    return [
        ("ACC100001", "Aarav Sharma", "SAVINGS", "ACTIVE", "125000.00"),
        ("ACC100002", "Priya Nair", "CURRENT", "ACTIVE", "450000.00"),
        ("ACC100003", "Rohan Kulkarni", "SAVINGS", "ACTIVE", "8500.00"),
        ("ACC100004", "Ananya Reddy", "SAVINGS", "FROZEN", "62000.00"),
        ("ACC100005", "Vikram Menon", "CURRENT", "ACTIVE", "310000.00"),
        ("ACC100006", "Sneha Iyer", "SAVINGS", "DORMANT", "19500.00"),
        ("ACC100007", "Karthik Rao", "SAVINGS", "ACTIVE", "15000.00"),
        ("ACC100008", "Meera Deshmukh", "CURRENT", "ACTIVE", "520000.00"),
        ("ACC100009", "Siddharth Joshi", "SAVINGS", "ACTIVE", "9200.00"),
        ("ACC100010", "Divya Krishnan", "SAVINGS", "ACTIVE", "210000.00"),
    ]


def _seed_transactions():
    return [
        # Valid posted transactions
        ("TXN20261222001", "ACC100001", "UPI", "CREDIT", "15000.00"),
        ("TXN20261222002", "ACC100001", "NEFT", "DEBIT", "8500.00"),
        ("TXN20261222003", "ACC100002", "RTGS", "CREDIT", "120000.00"),
        ("TXN20261222004", "ACC100002", "NEFT", "DEBIT", "45000.00"),
        ("TXN20261222005", "ACC100005", "RTGS", "CREDIT", "75000.00"),
        ("TXN20261222006", "ACC100005", "ATM", "DEBIT", "10000.00"),
        ("TXN20261222007", "ACC100008", "NEFT", "CREDIT", "90000.00"),
        ("TXN20261222008", "ACC100008", "UPI", "DEBIT", "22500.00"),
        ("TXN20261222009", "ACC100010", "UPI", "CREDIT", "32000.00"),
        ("TXN20261222010", "ACC100010", "ATM", "DEBIT", "5000.00"),
        # 15 Exceptions (ERR-101 to ERR-105)
        ("TXN20261222051", "ACC100003", "UPI", "DEBIT", "12000.00"),   # ERR-101
        ("TXN20261222052", "ACC100007", "NEFT", "DEBIT", "25000.00"),  # ERR-101
        ("TXN20261222053", "ACC100009", "ATM", "DEBIT", "14000.00"),   # ERR-101
        ("TXN20261222054", "ACC100003", "ATM", "DEBIT", "9500.00"),    # ERR-101
        ("TXN20261222055", "ACC100009", "UPI", "DEBIT", "18500.00"),   # ERR-101
        ("TXN20261222001", "ACC100001", "UPI", "CREDIT", "15000.00"),  # ERR-102 (Dup)
        ("TXN20261222003", "ACC100002", "RTGS", "CREDIT", "120000.00"),# ERR-102 (Dup)
        ("TXN20261222006", "ACC100005", "ATM", "DEBIT", "10000.00"),   # ERR-102 (Dup)
        ("TXN20261222056", "ACC100004", "NEFT", "DEBIT", "5000.00"),   # ERR-103 (Frozen)
        ("TXN20261222057", "ACC100004", "UPI", "CREDIT", "3000.00"),   # ERR-103 (Frozen)
        ("TXN20261222058", "ACC100006", "ATM", "DEBIT", "2000.00"),    # ERR-103 (Dormant)
        ("TXN20261222059", "ACC100001", "UPI", "DEBIT", "-500.00"),    # ERR-104 (Negative)
        ("TXN20261222060", "ACC100002", "NEFT", "CREDIT", "0.00"),     # ERR-104 (Zero)
        ("TXN20261222061", "ACC999001", "NEFT", "DEBIT", "7500.00"),   # ERR-105 (Missing Acct)
        ("TXN20261222062", "ACC999002", "UPI", "CREDIT", "4200.00"),   # ERR-105 (Missing Acct)
    ]


def run_eod_batch(reset_first: bool = True, db_path: str = DEFAULT_DB_PATH) -> dict:
    with get_conn(db_path) as conn:
        _init_schema(conn)
        if reset_first:
            conn.executescript(
                """
                DELETE FROM TB_EXCEPTIONS;
                DELETE FROM TB_TXN_STAGING;
                DELETE FROM TB_EOD_AUDIT_LOG;
                DELETE FROM TB_ACCOUNTS;
                """
            )
            for acc_id, name, atype, status, bal in _seed_accounts():
                conn.execute(
                    "INSERT INTO TB_ACCOUNTS VALUES (?, ?, ?, ?, ?, ?)",
                    (acc_id, name, atype, status, bal, bal),
                )

        acct_rows = conn.execute("SELECT * FROM TB_ACCOUNTS").fetchall()
        accounts = {r["ACCT_ID"]: dict(r) for r in acct_rows}
        balances = {k: dec(v["CURRENT_BAL"]) for k, v in accounts.items()}
        opening_total = sum(balances.values(), Decimal("0.00"))

        seen_refs = set()
        total_credits = Decimal("0.00")
        total_debits = Decimal("0.00")
        dup_counter = 1

        for ref, acct_id, channel, ttype, amt_str in _seed_transactions():
            amt = dec(amt_str)
            err_code = None

            if ref in seen_refs:
                err_code = "ERR-102"
            elif amt <= Decimal("0.00"):
                err_code = "ERR-104"
            elif acct_id not in accounts:
                err_code = "ERR-105"
            elif accounts[acct_id]["ACCT_STATUS"] in ("FROZEN", "DORMANT"):
                err_code = "ERR-103"
            elif ttype == "DEBIT" and balances[acct_id] < amt:
                err_code = "ERR-101"

            seen_refs.add(ref)

            if err_code:
                exc_ref = ref if err_code != "ERR-102" else f"{ref}-D{dup_counter}"
                if err_code == "ERR-102":
                    dup_counter += 1
                conn.execute(
                    """
                    INSERT INTO TB_TXN_STAGING (TXN_REF_ID, ACCT_ID, CHANNEL, TXN_TYPE, TXN_AMOUNT, PROC_STATUS, ERR_CODE)
                    VALUES (?, ?, ?, ?, ?, 'E', ?)
                    """,
                    (ref, acct_id, channel, ttype, str(amt), err_code),
                )
                conn.execute(
                    """
                    INSERT OR IGNORE INTO TB_EXCEPTIONS
                    (TXN_REF_ID, ACCT_ID, ERR_CODE, ERR_DESC, TXN_AMOUNT, EXC_STATUS, OVERRIDE_BY, OVERRIDE_NOTE, OVERRIDE_TS)
                    VALUES (?, ?, ?, ?, ?, 'O', '', '', '')
                    """,
                    (exc_ref, acct_id, err_code, ERR_DESC[err_code], str(amt)),
                )
            else:
                if ttype == "CREDIT":
                    balances[acct_id] += amt
                    total_credits += amt
                else:
                    balances[acct_id] -= amt
                    total_debits += amt
                conn.execute(
                    """
                    INSERT INTO TB_TXN_STAGING (TXN_REF_ID, ACCT_ID, CHANNEL, TXN_TYPE, TXN_AMOUNT, PROC_STATUS, ERR_CODE)
                    VALUES (?, ?, ?, ?, ?, 'S', '')
                    """,
                    (ref, acct_id, channel, ttype, str(amt)),
                )

        # Rule R-04: Savings min-balance fee (₹250.00 if closing < ₹10,000.00)
        fees_charged = Decimal("0.00")
        min_bal = Decimal("10000.00")
        fee_amt = Decimal("250.00")
        for acct_id, info in accounts.items():
            if info["ACCT_TYPE"] == "SAVINGS" and info["ACCT_STATUS"] == "ACTIVE" and balances[acct_id] < min_bal:
                balances[acct_id] -= fee_amt
                fees_charged += fee_amt

        for acct_id, bal in balances.items():
            conn.execute(
                "UPDATE TB_ACCOUNTS SET CURRENT_BAL = ? WHERE ACCT_ID = ?",
                (str(bal), acct_id),
            )

        closing_total = sum(balances.values(), Decimal("0.00"))
        override_adj = Decimal("0.00")
        expected = opening_total + total_credits - total_debits - fees_charged + override_adj
        variance = closing_total - expected
        batch_id = "EOD202612221"
        rc = "0004" if variance == Decimal("0.00") else "0012"

        conn.execute(
            """
            INSERT OR REPLACE INTO TB_EOD_AUDIT_LOG VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                batch_id,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                str(opening_total),
                str(total_credits),
                str(total_debits),
                str(fees_charged),
                str(override_adj),
                str(closing_total),
                str(variance),
                rc,
            ),
        )
        conn.commit()
        return {"batch_run_id": batch_id, "return_code": rc, "variance": str(variance)}


def ensure_ready(db_path: str = DEFAULT_DB_PATH):
    with get_conn(db_path) as conn:
        _init_schema(conn)
        cnt = conn.execute("SELECT COUNT(*) FROM TB_EOD_AUDIT_LOG").fetchone()[0]
    if cnt == 0:
        run_eod_batch(reset_first=True, db_path=db_path)


def get_next_open_exception(current_ref: str, db_path: str = DEFAULT_DB_PATH):
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT TXN_REF_ID FROM TB_EXCEPTIONS WHERE EXC_STATUS = 'O' ORDER BY EXC_ID ASC"
        ).fetchall()
    refs = [r["TXN_REF_ID"] for r in rows]
    if not refs:
        return None
    if current_ref in refs:
        idx = (refs.index(current_ref) + 1) % len(refs)
        return refs[idx]
    return refs[0]


def cics_eod1_transaction(action: str, txn_ref: str, teller_id: str, note: str = "", db_path: str = DEFAULT_DB_PATH) -> dict:
    ref = txn_ref.strip().upper()
    act = action.strip().upper()
    with get_conn(db_path) as conn:
        exc = conn.execute("SELECT * FROM TB_EXCEPTIONS WHERE TXN_REF_ID = ?", (ref,)).fetchone()
        if not exc:
            return {
                "txn_ref": ref, "acct_id": "", "cust_name": "", "err_code": "", "err_desc": "",
                "txn_amt": "", "curr_bal": "", "exc_status": "", "override_by": "",
                "sqlcode": 100, "message": f"SQLCODE +100: TXN REF '{ref}' NOT FOUND IN TB_EXCEPTIONS.",
            }

        acct = conn.execute("SELECT * FROM TB_ACCOUNTS WHERE ACCT_ID = ?", (exc["ACCT_ID"],)).fetchone()
        cust_name = acct["CUST_NAME"] if acct else "UNKNOWN / NOT IN MASTER"
        curr_bal_str = acct["CURRENT_BAL"] if acct else "N/A"
        msg = "INQUIRY COMPLETE - PRESS A TO APPROVE OR R TO REJECT."
        sqlcode = 0

        if act == "A":
            if exc["EXC_STATUS"] != "O":
                msg = f"ALREADY RESOLVED ({STATUS_LABELS[exc['EXC_STATUS']]}) BY {exc['OVERRIDE_BY']}."
            elif exc["ERR_CODE"] != "ERR-101":
                sqlcode = -999
                msg = f"POLICY BLOCK (R-07): {exc['ERR_CODE']} CANNOT BE OVERRIDDEN. ROLLBACK."
            else:
                amt = dec(exc["TXN_AMOUNT"])
                new_bal = dec(acct["CURRENT_BAL"]) - amt
                ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn.execute("UPDATE TB_ACCOUNTS SET CURRENT_BAL = ? WHERE ACCT_ID = ?", (str(new_bal), exc["ACCT_ID"]))
                conn.execute(
                    """
                    UPDATE TB_EXCEPTIONS
                    SET EXC_STATUS = 'A', OVERRIDE_BY = ?, OVERRIDE_NOTE = ?, OVERRIDE_TS = ?
                    WHERE TXN_REF_ID = ?
                    """,
                    (teller_id, note or "Supervisor override approved", ts, ref),
                )
                audit = conn.execute("SELECT * FROM TB_EOD_AUDIT_LOG ORDER BY RUN_DATE DESC LIMIT 1").fetchone()
                new_ovr = dec(audit["OVERRIDE_ADJ"]) - amt
                new_closing = dec(audit["CLOSING_BAL"]) - amt
                expected = (
                    dec(audit["OPENING_BAL"])
                    + dec(audit["TOTAL_CREDITS"])
                    - dec(audit["TOTAL_DEBITS"])
                    - dec(audit["FEES_CHARGED"])
                    + new_ovr
                )
                variance = new_closing - expected
                conn.execute(
                    """
                    UPDATE TB_EOD_AUDIT_LOG
                    SET OVERRIDE_ADJ = ?, CLOSING_BAL = ?, VARIANCE_AMT = ?
                    WHERE BATCH_RUN_ID = ?
                    """,
                    (str(new_ovr), str(new_closing), str(variance), audit["BATCH_RUN_ID"]),
                )
                conn.commit()
                curr_bal_str = str(new_bal)
                msg = f"SYNCPOINT OK: OVERRIDE APPROVED BY {teller_id}. VARIANCE: ₹{variance:.2f}."

        elif act == "R":
            if exc["EXC_STATUS"] != "O":
                msg = f"ALREADY RESOLVED ({STATUS_LABELS[exc['EXC_STATUS']]}) BY {exc['OVERRIDE_BY']}."
            else:
                ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn.execute(
                    """
                    UPDATE TB_EXCEPTIONS
                    SET EXC_STATUS = 'R', OVERRIDE_BY = ?, OVERRIDE_NOTE = ?, OVERRIDE_TS = ?
                    WHERE TXN_REF_ID = ?
                    """,
                    (teller_id, note or "Rejected by operations", ts, ref),
                )
                conn.commit()
                msg = f"SYNCPOINT OK: EXCEPTION REJECTED BY {teller_id}. NO LEDGER IMPACT."

        exc = conn.execute("SELECT * FROM TB_EXCEPTIONS WHERE TXN_REF_ID = ?", (ref,)).fetchone()
        return {
            "txn_ref": exc["TXN_REF_ID"],
            "acct_id": exc["ACCT_ID"],
            "cust_name": cust_name,
            "err_code": exc["ERR_CODE"],
            "err_desc": exc["ERR_DESC"],
            "txn_amt": f"INR {dec(exc['TXN_AMOUNT']):,.2f}",
            "curr_bal": f"INR {dec(curr_bal_str):,.2f}" if curr_bal_str != "N/A" else "N/A",
            "exc_status": STATUS_LABELS.get(exc["EXC_STATUS"], exc["EXC_STATUS"]),
            "override_by": exc["OVERRIDE_BY"] or "",
            "sqlcode": sqlcode,
            "message": msg,
        }