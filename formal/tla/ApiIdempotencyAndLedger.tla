---- MODULE ApiIdempotencyAndLedger ----
EXTENDS Naturals, FiniteSets

(*
 * basisbook API Idempotency-Key & Append-Only Audit Ledger Concurrency Model
 *
 * Grounded in:
 *   - IETF draft-ietf-httpapi-idempotency-key-header (400 / 409 / 422 semantics)
 *   - Stripe / AWS atomic lock reservation (Init -> IN_PROGRESS -> COMPLETED)
 *   - Robert Daigneau, Service Design Patterns (Idempotent Retry)
 *   - Martin Kleppmann, Designing Data-Intensive Applications (atomic writes)
 *
 * Verifies under arbitrary concurrent interleavings, retries, payload mismatches,
 * and pre-commit crashes:
 *   1. Exactly-once side effect: ledgerWriteCount[k] <= 1 and COMPLETED <=> 1 write
 *   2. Zero writes while IN_PROGRESS (no uncommitted leak into audit ledger)
 *   3. Mutual exclusion on lock ownership for any key
 *   4. Replays (200 X-Idempotency-Replayed) only occur for COMPLETED + same payload
 *   5. Payload mismatch (422) never shares the original payload hash
 *   6. Concurrent in-flight contention (409) never corrupts or duplicates state
 *   7. Zero deadlocks across all reachable states
 *)

CONSTANTS Clients, Keys, Payloads

VARIABLES
    keyStatus,
    keyPayload,
    keyOwner,
    clientStatus,
    clientKey,
    clientPayload,
    ledgerWriteCount

vars == <<
    keyStatus,
    keyPayload,
    keyOwner,
    clientStatus,
    clientKey,
    clientPayload,
    ledgerWriteCount
>>

KeyStatuses == {"ABSENT", "IN_PROGRESS", "COMPLETED"}

ClientStatuses == {
    "IDLE",
    "SENT",
    "LOCK_HELD",
    "DONE_200",
    "DONE_REPLAY_200",
    "DONE_409",
    "DONE_422",
    "CRASHED_BEFORE_COMMIT"
}

TerminalClientStatuses == {"DONE_200", "DONE_REPLAY_200", "DONE_422"}

Init ==
    /\ keyStatus = [k \in Keys |-> "ABSENT"]
    /\ keyPayload = [k \in Keys |-> "NONE"]
    /\ keyOwner = [k \in Keys |-> "NONE"]
    /\ clientStatus = [c \in Clients |-> "IDLE"]
    /\ clientKey = [c \in Clients |-> "NONE"]
    /\ clientPayload = [c \in Clients |-> "NONE"]
    /\ ledgerWriteCount = [k \in Keys |-> 0]

\* Client sends a POST calculation request with an Idempotency-Key and payload hash.
ClientSend(c, k, p) ==
    /\ clientStatus[c] = "IDLE"
    /\ clientStatus' = [clientStatus EXCEPT ![c] = "SENT"]
    /\ clientKey' = [clientKey EXCEPT ![c] = k]
    /\ clientPayload' = [clientPayload EXCEPT ![c] = p]
    /\ UNCHANGED <<keyStatus, keyPayload, keyOwner, ledgerWriteCount>>

\* Atomic SQLite BEGIN IMMEDIATE + UNIQUE insert claims an ABSENT key.
AcquireLockFirst(c) ==
    LET k == clientKey[c]
        p == clientPayload[c]
    IN
    /\ clientStatus[c] = "SENT"
    /\ k \in Keys
    /\ keyStatus[k] = "ABSENT"
    /\ keyStatus' = [keyStatus EXCEPT ![k] = "IN_PROGRESS"]
    /\ keyPayload' = [keyPayload EXCEPT ![k] = p]
    /\ keyOwner' = [keyOwner EXCEPT ![k] = c]
    /\ clientStatus' = [clientStatus EXCEPT ![c] = "LOCK_HELD"]
    /\ UNCHANGED <<clientKey, clientPayload, ledgerWriteCount>>

\* Lock holder commits calculation run + append-only audit entry + COMPLETED response atomically.
CommitSuccess(c) ==
    LET k == clientKey[c]
    IN
    /\ clientStatus[c] = "LOCK_HELD"
    /\ k \in Keys
    /\ keyStatus[k] = "IN_PROGRESS"
    /\ keyOwner[k] = c
    /\ keyStatus' = [keyStatus EXCEPT ![k] = "COMPLETED"]
    /\ keyOwner' = [keyOwner EXCEPT ![k] = "NONE"]
    /\ ledgerWriteCount' = [ledgerWriteCount EXCEPT ![k] = ledgerWriteCount[k] + 1]
    /\ clientStatus' = [clientStatus EXCEPT ![c] = "DONE_200"]
    /\ UNCHANGED <<keyPayload, clientKey, clientPayload>>

\* Crash or transient 5xx before commit rolls back SQLite transaction and releases IN_PROGRESS lock.
CrashAndReleaseLock(c) ==
    LET k == clientKey[c]
    IN
    /\ clientStatus[c] = "LOCK_HELD"
    /\ k \in Keys
    /\ keyStatus[k] = "IN_PROGRESS"
    /\ keyOwner[k] = c
    /\ keyStatus' = [keyStatus EXCEPT ![k] = "ABSENT"]
    /\ keyPayload' = [keyPayload EXCEPT ![k] = "NONE"]
    /\ keyOwner' = [keyOwner EXCEPT ![k] = "NONE"]
    /\ clientStatus' = [clientStatus EXCEPT ![c] = "CRASHED_BEFORE_COMMIT"]
    /\ UNCHANGED <<clientKey, clientPayload, ledgerWriteCount>>

\* Concurrent arrival while IN_PROGRESS (regardless of payload) receives HTTP 409 Conflict.
\* TLC counterexample discovery: returning permanent 422 while IN_PROGRESS causes a Dirty-Read
\* anomaly if the lock holder crashes and rolls back before commit. Only COMPLETED keys emit 422.
RejectInProgress409(c) ==
    LET k == clientKey[c]
    IN
    /\ clientStatus[c] = "SENT"
    /\ k \in Keys
    /\ keyStatus[k] = "IN_PROGRESS"
    /\ clientStatus' = [clientStatus EXCEPT ![c] = "DONE_409"]
    /\ UNCHANGED <<keyStatus, keyPayload, keyOwner, clientKey, clientPayload, ledgerWriteCount>>

\* Reusing a COMPLETED Idempotency-Key with a DIFFERENT payload receives HTTP 422 Unprocessable Content.
RejectPayloadMismatch422(c) ==
    LET k == clientKey[c]
        p == clientPayload[c]
    IN
    /\ clientStatus[c] = "SENT"
    /\ k \in Keys
    /\ keyStatus[k] = "COMPLETED"
    /\ keyPayload[k] /= p
    /\ clientStatus' = [clientStatus EXCEPT ![c] = "DONE_422"]
    /\ UNCHANGED <<keyStatus, keyPayload, keyOwner, clientKey, clientPayload, ledgerWriteCount>>

\* Retry after COMPLETED with identical payload replays cached 200 without creating a second ledger entry.
ReplayCompleted200(c) ==
    LET k == clientKey[c]
        p == clientPayload[c]
    IN
    /\ clientStatus[c] = "SENT"
    /\ k \in Keys
    /\ keyStatus[k] = "COMPLETED"
    /\ keyPayload[k] = p
    /\ clientStatus' = [clientStatus EXCEPT ![c] = "DONE_REPLAY_200"]
    /\ UNCHANGED <<keyStatus, keyPayload, keyOwner, clientKey, clientPayload, ledgerWriteCount>>

\* Client that received 409 Conflict or crashed before commit safely retries with the same key and payload.
RetrySafe(c) ==
    /\ clientStatus[c] \in {"DONE_409", "CRASHED_BEFORE_COMMIT"}
    /\ clientStatus' = [clientStatus EXCEPT ![c] = "SENT"]
    /\ UNCHANGED <<keyStatus, keyPayload, keyOwner, clientKey, clientPayload, ledgerWriteCount>>

\* Quiescent stuttering once every client has reached a terminal HTTP outcome.
StutterTerminal ==
    /\ \A c \in Clients : clientStatus[c] \in TerminalClientStatuses
    /\ UNCHANGED vars

Next ==
    \/ \E c \in Clients, k \in Keys, p \in Payloads : ClientSend(c, k, p)
    \/ \E c \in Clients : AcquireLockFirst(c)
    \/ \E c \in Clients : CommitSuccess(c)
    \/ \E c \in Clients : CrashAndReleaseLock(c)
    \/ \E c \in Clients : RejectInProgress409(c)
    \/ \E c \in Clients : RejectPayloadMismatch422(c)
    \/ \E c \in Clients : ReplayCompleted200(c)
    \/ \E c \in Clients : RetrySafe(c)
    \/ StutterTerminal

Spec == Init /\ [][Next]_vars

(* ---- Safety Invariants ---- *)

TypeOK ==
    /\ keyStatus \in [Keys -> KeyStatuses]
    /\ keyPayload \in [Keys -> Payloads \cup {"NONE"}]
    /\ keyOwner \in [Keys -> Clients \cup {"NONE"}]
    /\ clientStatus \in [Clients -> ClientStatuses]
    /\ clientKey \in [Clients -> Keys \cup {"NONE"}]
    /\ clientPayload \in [Clients -> Payloads \cup {"NONE"}]
    /\ ledgerWriteCount \in [Keys -> 0..1]

ExactlyOnceSideEffect ==
    \A k \in Keys :
        /\ ledgerWriteCount[k] <= 1
        /\ (keyStatus[k] = "COMPLETED") <=> (ledgerWriteCount[k] = 1)

NoLedgerWriteWhileInProgress ==
    \A k \in Keys :
        keyStatus[k] = "IN_PROGRESS" => ledgerWriteCount[k] = 0

SingleLockOwner ==
    \A c1, c2 \in Clients :
        (clientStatus[c1] = "LOCK_HELD" /\ clientStatus[c2] = "LOCK_HELD" /\ clientKey[c1] = clientKey[c2])
            => c1 = c2

ReplayRequiresCompletedSamePayload ==
    \A c \in Clients :
        clientStatus[c] = "DONE_REPLAY_200" =>
            /\ clientKey[c] \in Keys
            /\ keyStatus[clientKey[c]] = "COMPLETED"
            /\ clientPayload[c] = keyPayload[clientKey[c]]

MismatchNeverSharesOriginalPayload ==
    \A c \in Clients :
        clientStatus[c] = "DONE_422" =>
            /\ clientKey[c] \in Keys
            /\ keyPayload[clientKey[c]] /= clientPayload[c]

====
