       IDENTIFICATION DIVISION.
       PROGRAM-ID. EOD-BATCH.
       AUTHOR. CORE-BANKING-DEMO.
      ******************************************************************
      * NIGHTLY END-OF-DAY (EOD) BATCH PROCESSOR
      * VALIDATES DEBITS/CREDITS, FLAGS EXCEPTIONS:
      *   ERR-101: INSUFFICIENT FUNDS
      *   ERR-102: DUPLICATE TRANSACTION REFERENCE
      *   ERR-103: FROZEN OR DORMANT ACCOUNT
      * COMPUTES OPENING/CLOSING BALANCES & WRITES EXCEPTION REPORT.
      ******************************************************************

       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT ACCT-IN ASSIGN TO "data/accounts.csv"
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT TXN-IN ASSIGN TO "data/transactions.csv"
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT ACCT-OUT ASSIGN TO "data/accounts_updated.csv"
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT ERR-OUT ASSIGN TO "data/exceptions_report.csv"
               ORGANIZATION IS LINE SEQUENTIAL.

       DATA DIVISION.
       FILE SECTION.
       FD  ACCT-IN.
       01  ACCT-IN-REC              PIC X(120).

       FD  TXN-IN.
       01  TXN-IN-REC               PIC X(120).

       FD  ACCT-OUT.
       01  ACCT-OUT-REC             PIC X(120).

       FD  ERR-OUT.
       01  ERR-OUT-REC              PIC X(150).

       WORKING-STORAGE SECTION.
       01  WS-EOF-ACCT              PIC X VALUE 'N'.
       01  WS-EOF-TXN               PIC X VALUE 'N'.
       01  WS-HEADER-SKIPPED        PIC X VALUE 'N'.

       01  WS-ACCT-COUNT            PIC 9(4) VALUE 0.
       01  WS-REF-COUNT             PIC 9(4) VALUE 0.
       01  WS-IDX                   PIC 9(4) VALUE 0.
       01  WS-R-IDX                 PIC 9(4) VALUE 0.
       01  WS-FOUND                 PIC X VALUE 'N'.
       01  WS-DUP-FOUND             PIC X VALUE 'N'.

       01  WS-TOTAL-PROCESSED       PIC 9(5) VALUE 0.
       01  WS-TOTAL-ERRORS          PIC 9(5) VALUE 0.
       01  WS-TOTAL-OPENING         PIC S9(11)V99 VALUE 0.
       01  WS-TOTAL-CLOSING         PIC S9(11)V99 VALUE 0.

       01  WS-ACCT-TABLE.
           05  WS-ACCT-ENTRY OCCURS 500 TIMES.
               10  T-ACCT-ID        PIC X(12).
               10  T-HOLDER         PIC X(30).
               10  T-STATUS         PIC X(10).
               10  T-OPEN-BAL       PIC S9(9)V99.
               10  T-CURR-BAL       PIC S9(9)V99.

       01  WS-REF-TABLE.
           05  T-TXN-REF            PIC X(16) OCCURS 1000 TIMES.

       01  WS-PARSED-ACCT.
           05  P-ACCT-ID            PIC X(12).
           05  P-HOLDER             PIC X(30).
           05  P-STATUS             PIC X(10).
           05  P-BAL-STR            PIC X(20).
           05  P-BAL-NUM            PIC S9(9)V99.

       01  WS-PARSED-TXN.
           05  P-TXN-REF            PIC X(16).
           05  P-TXN-ACCT           PIC X(12).
           05  P-TXN-TYPE           PIC X(10).
           05  P-TXN-AMT-STR        PIC X(20).
           05  P-TXN-AMT            PIC S9(9)V99.
           05  P-TXN-DATE           PIC X(10).

       01  WS-DISP-BAL              PIC -ZZZZZZZ9.99.
       01  WS-DISP-OPEN             PIC -ZZZZZZZ9.99.
       01  WS-DISP-AMT              PIC -ZZZZZZZ9.99.

       PROCEDURE DIVISION.
       0000-MAIN.
           PERFORM 1000-LOAD-ACCOUNTS
           PERFORM 2000-PROCESS-TRANSACTIONS
           PERFORM 3000-WRITE-UPDATED-ACCOUNTS
           PERFORM 4000-DISPLAY-SUMMARY
           STOP RUN.

       1000-LOAD-ACCOUNTS.
           OPEN INPUT ACCT-IN
           MOVE 'N' TO WS-HEADER-SKIPPED
           PERFORM UNTIL WS-EOF-ACCT = 'Y'
               READ ACCT-IN
                   AT END MOVE 'Y' TO WS-EOF-ACCT
                   NOT AT END
                       IF WS-HEADER-SKIPPED = 'N'
                           MOVE 'Y' TO WS-HEADER-SKIPPED
                       ELSE
                           PERFORM 1100-PARSE-ACCOUNT
                       END-IF
               END-READ
           END-PERFORM
           CLOSE ACCT-IN.

       1100-PARSE-ACCOUNT.
           UNSTRING ACCT-IN-REC DELIMITED BY ','
               INTO P-ACCT-ID, P-HOLDER, P-STATUS, P-BAL-STR
           END-UNSTRING
           COMPUTE P-BAL-NUM = FUNCTION NUMVAL(P-BAL-STR)
           ADD 1 TO WS-ACCT-COUNT
           MOVE P-ACCT-ID TO T-ACCT-ID(WS-ACCT-COUNT)
           MOVE P-HOLDER  TO T-HOLDER(WS-ACCT-COUNT)
           MOVE FUNCTION UPPER-CASE(FUNCTION TRIM(P-STATUS))
                          TO T-STATUS(WS-ACCT-COUNT)
           MOVE P-BAL-NUM TO T-OPEN-BAL(WS-ACCT-COUNT)
           MOVE P-BAL-NUM TO T-CURR-BAL(WS-ACCT-COUNT)
           ADD P-BAL-NUM  TO WS-TOTAL-OPENING.

       2000-PROCESS-TRANSACTIONS.
           OPEN INPUT TXN-IN
           OPEN OUTPUT ERR-OUT
           MOVE "TXN_REF,ACCOUNT_ID,TXN_TYPE,AMOUNT,ERROR_CODE,REASON"
               TO ERR-OUT-REC
           WRITE ERR-OUT-REC

           MOVE 'N' TO WS-HEADER-SKIPPED
           PERFORM UNTIL WS-EOF-TXN = 'Y'
               READ TXN-IN
                   AT END MOVE 'Y' TO WS-EOF-TXN
                   NOT AT END
                       IF WS-HEADER-SKIPPED = 'N'
                           MOVE 'Y' TO WS-HEADER-SKIPPED
                       ELSE
                           PERFORM 2100-VALIDATE-AND-POST
                       END-IF
               END-READ
           END-PERFORM
           CLOSE TXN-IN
           CLOSE ERR-OUT.

       2100-VALIDATE-AND-POST.
           UNSTRING TXN-IN-REC DELIMITED BY ','
               INTO P-TXN-REF, P-TXN-ACCT, P-TXN-TYPE,
                    P-TXN-AMT-STR, P-TXN-DATE
           END-UNSTRING
           COMPUTE P-TXN-AMT = FUNCTION NUMVAL(P-TXN-AMT-STR)
           MOVE FUNCTION UPPER-CASE(FUNCTION TRIM(P-TXN-TYPE))
               TO P-TXN-TYPE

      *    CHECK FOR DUPLICATE REF (ERR-102)
           MOVE 'N' TO WS-DUP-FOUND
           PERFORM VARYING WS-R-IDX FROM 1 BY 1
               UNTIL WS-R-IDX > WS-REF-COUNT OR WS-DUP-FOUND = 'Y'
               IF T-TXN-REF(WS-R-IDX) = P-TXN-REF
                   MOVE 'Y' TO WS-DUP-FOUND
               END-IF
           END-PERFORM

           IF WS-DUP-FOUND = 'Y'
               PERFORM 2200-LOG-DUP
               EXIT PARAGRAPH
           ELSE
               ADD 1 TO WS-REF-COUNT
               MOVE P-TXN-REF TO T-TXN-REF(WS-REF-COUNT)
           END-IF

      *    LOCATE ACCOUNT
           MOVE 'N' TO WS-FOUND
           PERFORM VARYING WS-IDX FROM 1 BY 1
               UNTIL WS-IDX > WS-ACCT-COUNT OR WS-FOUND = 'Y'
               IF T-ACCT-ID(WS-IDX) = P-TXN-ACCT
                   MOVE 'Y' TO WS-FOUND
                   SUBTRACT 1 FROM WS-IDX
               END-IF
           END-PERFORM

           IF WS-FOUND = 'N'
               EXIT PARAGRAPH
           END-IF

           ADD 1 TO WS-IDX

      *    CHECK FROZEN OR DORMANT STATUS (ERR-103)
           IF T-STATUS(WS-IDX) = 'FROZEN' OR
              T-STATUS(WS-IDX) = 'DORMANT'
               PERFORM 2300-LOG-FROZEN
               EXIT PARAGRAPH
           END-IF

      *    PROCESS DEBIT OR CREDIT
           IF P-TXN-TYPE = 'DEBIT'
               IF T-CURR-BAL(WS-IDX) < P-TXN-AMT
                   PERFORM 2400-LOG-NSF
               ELSE
                   SUBTRACT P-TXN-AMT FROM T-CURR-BAL(WS-IDX)
                   ADD 1 TO WS-TOTAL-PROCESSED
               END-IF
           ELSE IF P-TXN-TYPE = 'CREDIT'
               ADD P-TXN-AMT TO T-CURR-BAL(WS-IDX)
               ADD 1 TO WS-TOTAL-PROCESSED
           END-IF.

       2200-LOG-DUP.
           MOVE P-TXN-AMT TO WS-DISP-AMT
           STRING FUNCTION TRIM(P-TXN-REF) DELIMITED BY SIZE
                  "," DELIMITED BY SIZE
                  FUNCTION TRIM(P-TXN-ACCT) DELIMITED BY SIZE
                  "," DELIMITED BY SIZE
                  FUNCTION TRIM(P-TXN-TYPE) DELIMITED BY SIZE
                  "," DELIMITED BY SIZE
                  FUNCTION TRIM(WS-DISP-AMT) DELIMITED BY SIZE
                  ",ERR-102,Duplicate Transaction Reference"
                  DELIMITED BY SIZE
                  INTO ERR-OUT-REC
           END-STRING
           WRITE ERR-OUT-REC
           ADD 1 TO WS-TOTAL-ERRORS.

       2300-LOG-FROZEN.
           MOVE P-TXN-AMT TO WS-DISP-AMT
           STRING FUNCTION TRIM(P-TXN-REF) DELIMITED BY SIZE
                  "," DELIMITED BY SIZE
                  FUNCTION TRIM(P-TXN-ACCT) DELIMITED BY SIZE
                  "," DELIMITED BY SIZE
                  FUNCTION TRIM(P-TXN-TYPE) DELIMITED BY SIZE
                  "," DELIMITED BY SIZE
                  FUNCTION TRIM(WS-DISP-AMT) DELIMITED BY SIZE
                  ",ERR-103,Frozen or Dormant Account"
                  DELIMITED BY SIZE
                  INTO ERR-OUT-REC
           END-STRING
           WRITE ERR-OUT-REC
           ADD 1 TO WS-TOTAL-ERRORS.

       2400-LOG-NSF.
           MOVE P-TXN-AMT TO WS-DISP-AMT
           STRING FUNCTION TRIM(P-TXN-REF) DELIMITED BY SIZE
                  "," DELIMITED BY SIZE
                  FUNCTION TRIM(P-TXN-ACCT) DELIMITED BY SIZE
                  "," DELIMITED BY SIZE
                  FUNCTION TRIM(P-TXN-TYPE) DELIMITED BY SIZE
                  "," DELIMITED BY SIZE
                  FUNCTION TRIM(WS-DISP-AMT) DELIMITED BY SIZE
                  ",ERR-101,Insufficient Funds"
                  DELIMITED BY SIZE
                  INTO ERR-OUT-REC
           END-STRING
           WRITE ERR-OUT-REC
           ADD 1 TO WS-TOTAL-ERRORS.

       3000-WRITE-UPDATED-ACCOUNTS.
           OPEN OUTPUT ACCT-OUT
           MOVE "ACCOUNT_ID,HOLDER,STATUS,OPENING_BAL,CLOSING_BAL"
               TO ACCT-OUT-REC
           WRITE ACCT-OUT-REC

           PERFORM VARYING WS-IDX FROM 1 BY 1
               UNTIL WS-IDX > WS-ACCT-COUNT
               MOVE T-OPEN-BAL(WS-IDX) TO WS-DISP-OPEN
               MOVE T-CURR-BAL(WS-IDX) TO WS-DISP-BAL
               ADD  T-CURR-BAL(WS-IDX) TO WS-TOTAL-CLOSING

               MOVE SPACES TO ACCT-OUT-REC
               STRING FUNCTION TRIM(T-ACCT-ID(WS-IDX))
                      DELIMITED BY SIZE
                      "," DELIMITED BY SIZE
                      FUNCTION TRIM(T-HOLDER(WS-IDX))
                      DELIMITED BY SIZE
                      "," DELIMITED BY SIZE
                      FUNCTION TRIM(T-STATUS(WS-IDX))
                      DELIMITED BY SIZE
                      "," DELIMITED BY SIZE
                      FUNCTION TRIM(WS-DISP-OPEN)
                      DELIMITED BY SIZE
                      "," DELIMITED BY SIZE
                      FUNCTION TRIM(WS-DISP-BAL)
                      DELIMITED BY SIZE
                      INTO ACCT-OUT-REC
               END-STRING
               WRITE ACCT-OUT-REC
           END-PERFORM
           CLOSE ACCT-OUT.

       4000-DISPLAY-SUMMARY.
           DISPLAY "========================================"
           DISPLAY "  CORE BANKING EOD BATCH COMPLETE"
           DISPLAY "========================================"
           DISPLAY "ACCOUNTS LOADED      : " WS-ACCT-COUNT
           DISPLAY "TXNS POSTED          : " WS-TOTAL-PROCESSED
           DISPLAY "EXCEPTIONS FLAGGED   : " WS-TOTAL-ERRORS
           MOVE WS-TOTAL-OPENING TO WS-DISP-OPEN
           MOVE WS-TOTAL-CLOSING TO WS-DISP-BAL
           DISPLAY "TOTAL OPENING BAL    : " WS-DISP-OPEN
           DISPLAY "TOTAL CLOSING BAL    : " WS-DISP-BAL
           DISPLAY "========================================".