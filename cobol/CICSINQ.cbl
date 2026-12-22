       IDENTIFICATION DIVISION.
       PROGRAM-ID. CICSINQ.
       AUTHOR. VISHNU VARDHAN REDDY M.
      *================================================================*
      * TRANSACTION ID : EOD1                                          *
      * PURPOSE        : Pseudo-conversational CICS screen to inquire  *
      *                  and override EOD batch exceptions in DB2.     *
      *================================================================*
       ENVIRONMENT DIVISION.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-COMMAREA.
           05  CA-TXN-REF         PIC X(14) VALUE SPACES.
           05  CA-PREV-STATE      PIC X(01) VALUE 'I'.
       01  WS-RESP                PIC S9(8) COMP VALUE 0.
       01  WS-SQL-VARS.
           05  HV-TXN-REF         PIC X(14).
           05  HV-ACCT-ID         PIC X(12).
           05  HV-ERR-CODE        PIC X(07).
           05  HV-TXN-AMT         PIC S9(13)V99 COMP-3.
           05  HV-EXC-STATUS      PIC X(01).
           05  HV-OVERRIDE-BY     PIC X(08).
           EXEC SQL INCLUDE SQLCA END-EXEC.
           COPY EODINQ.

       LINKAGE SECTION.
       01  DFHCOMMAREA            PIC X(15).

       PROCEDURE DIVISION.
       0000-MAIN.
           IF EIBCALEN = 0
               MOVE LOW-VALUES TO EODMAPO
               MOVE 'ENTER TXN REF ID AND ACTION (I=INQ, A=APP, R=REJ)'
                    TO MSGO
               EXEC CICS SEND MAP('EODMAP') MAPSET('EODINQ')
                    ERASE CURSOR END-EXEC
           ELSE
               MOVE DFHCOMMAREA TO WS-COMMAREA
               PERFORM 1000-PROCESS-INPUT
           END-IF.

           EXEC CICS RETURN TRANSID('EOD1')
                COMMAREA(WS-COMMAREA)
                LENGTH(LENGTH OF WS-COMMAREA)
           END-EXEC.

       1000-PROCESS-INPUT.
           EXEC CICS RECEIVE MAP('EODMAP') MAPSET('EODINQ')
                RESP(WS-RESP) END-EXEC.
           MOVE TXNREFI TO HV-TXN-REF.

           EVALUATE ACTIONI
               WHEN 'I'
                   PERFORM 2000-INQUIRE-EXCEPTION
               WHEN 'A'
                   MOVE 'A' TO HV-EXC-STATUS
                   PERFORM 3000-UPDATE-EXCEPTION
               WHEN 'R'
                   MOVE 'R' TO HV-EXC-STATUS
                   PERFORM 3000-UPDATE-EXCEPTION
               WHEN OTHER
                   MOVE 'INVALID ACTION. USE I, A, OR R.' TO MSGO
           END-EVALUATE.

           EXEC CICS SEND MAP('EODMAP') MAPSET('EODINQ')
                DATAONLY CURSOR END-EXEC.

       2000-INQUIRE-EXCEPTION.
           EXEC SQL
               SELECT ACCT_ID, ERR_CODE, TXN_AMOUNT, EXC_STATUS
                 INTO :HV-ACCT-ID, :HV-ERR-CODE,
                      :HV-TXN-AMT, :HV-EXC-STATUS
                 FROM TB_EXCEPTIONS
                WHERE TXN_REF_ID = :HV-TXN-REF
                 WITH UR
           END-EXEC.

           IF SQLCODE = 0
               MOVE HV-ACCT-ID    TO ACCTIDO
               MOVE HV-ERR-CODE   TO ERRCODEO
               MOVE HV-TXN-AMT    TO TXNAMTO
               MOVE HV-EXC-STATUS TO EXCSTO
               MOVE 'RECORD RETRIEVED FROM DB2.' TO MSGO
           ELSE
               MOVE 'EXCEPTION RECORD NOT FOUND.' TO MSGO
           END-IF.

       3000-UPDATE-EXCEPTION.
           MOVE EIBUSERID TO HV-OVERRIDE-BY.
           EXEC SQL
               UPDATE TB_EXCEPTIONS
                  SET EXC_STATUS  = :HV-EXC-STATUS,
                      OVERRIDE_BY = :HV-OVERRIDE-BY,
                      OVERRIDE_TS = CURRENT TIMESTAMP
                WHERE TXN_REF_ID  = :HV-TXN-REF
           END-EXEC.

           IF SQLCODE = 0
               EXEC CICS SYNCPOINT END-EXEC
               MOVE HV-EXC-STATUS TO EXCSTO
               MOVE 'OVERRIDE COMMITTED TO DB2.' TO MSGO
           ELSE
               EXEC CICS SYNCPOINT ROLLBACK END-EXEC
               MOVE 'DB2 UPDATE FAILED - ROLLED BACK.' TO MSGO
           END-IF.