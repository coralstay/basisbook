---- MODULE CommerceApprovalAndSettlement ----
EXTENDS Naturals, FiniteSets

(*
 * basisbook Multi-Actor Commerce & Linked-Venue Approval/Settlement State Machine
 *
 * Models the safety-critical lifecycle across:
 *   GeneralConsumer / MerchandisingMD / VenuePartner / ComplianceGate / FinanceReviewer
 *
 * Enforces:
 *   1. Fail-Closed Privacy Gate (PII-tainted requests never reach PRICED/APPROVED/SETTLED)
 *   2. Fail-Closed Regulatory Compliance Gate (alcohol online, medical claim, benchmark-only, outdoor unmitigated)
 *   3. Mandatory Approval Gate prior to customer confirmation and settlement
 *   4. Exactly-once settlement and refund finality (zero double-charging or double-refund)
 *   5. Atomic outdoor-to-indoor weather swap without duplicating settlement
 *)

CONSTANTS Requests

VARIABLES
    reqState,
    hasPii,
    hasComplianceBlock,
    isOutdoor,
    swappedToIndoor,
    approvedByHuman,
    settledCount,
    refundedCount

vars == <<
    reqState,
    hasPii,
    hasComplianceBlock,
    isOutdoor,
    swappedToIndoor,
    approvedByHuman,
    settledCount,
    refundedCount
>>

States == {
    "DRAFT",
    "PRIVACY_OK",
    "COMPLIANCE_OK",
    "PRICED",
    "PENDING_APPROVAL",
    "APPROVED",
    "CONFIRMED",
    "SETTLED",
    "REFUNDED",
    "BLOCKED"
}

TerminalStates == {"SETTLED", "REFUNDED", "BLOCKED"}

Init ==
    /\ reqState = [r \in Requests |-> "DRAFT"]
    /\ hasPii \in [Requests -> BOOLEAN]
    /\ hasComplianceBlock \in [Requests -> BOOLEAN]
    /\ isOutdoor \in [Requests -> BOOLEAN]
    /\ swappedToIndoor = [r \in Requests |-> FALSE]
    /\ approvedByHuman = [r \in Requests |-> FALSE]
    /\ settledCount = [r \in Requests |-> 0]
    /\ refundedCount = [r \in Requests |-> 0]

PassPrivacyGate(r) ==
    /\ reqState[r] = "DRAFT"
    /\ ~hasPii[r]
    /\ reqState' = [reqState EXCEPT ![r] = "PRIVACY_OK"]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, approvedByHuman, settledCount, refundedCount>>

BlockAtPrivacyGate(r) ==
    /\ reqState[r] = "DRAFT"
    /\ hasPii[r]
    /\ reqState' = [reqState EXCEPT ![r] = "BLOCKED"]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, approvedByHuman, settledCount, refundedCount>>

PassComplianceGate(r) ==
    /\ reqState[r] = "PRIVACY_OK"
    /\ ~hasComplianceBlock[r]
    /\ reqState' = [reqState EXCEPT ![r] = "COMPLIANCE_OK"]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, approvedByHuman, settledCount, refundedCount>>

BlockAtComplianceGate(r) ==
    /\ reqState[r] = "PRIVACY_OK"
    /\ hasComplianceBlock[r]
    /\ reqState' = [reqState EXCEPT ![r] = "BLOCKED"]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, approvedByHuman, settledCount, refundedCount>>

PriceRequest(r) ==
    /\ reqState[r] = "COMPLIANCE_OK"
    /\ reqState' = [reqState EXCEPT ![r] = "PRICED"]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, approvedByHuman, settledCount, refundedCount>>

SubmitForApproval(r) ==
    /\ reqState[r] = "PRICED"
    /\ reqState' = [reqState EXCEPT ![r] = "PENDING_APPROVAL"]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, approvedByHuman, settledCount, refundedCount>>

ApproveRequest(r) ==
    /\ reqState[r] = "PENDING_APPROVAL"
    /\ reqState' = [reqState EXCEPT ![r] = "APPROVED"]
    /\ approvedByHuman' = [approvedByHuman EXCEPT ![r] = TRUE]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, settledCount, refundedCount>>

RejectRequest(r) ==
    /\ reqState[r] = "PENDING_APPROVAL"
    /\ reqState' = [reqState EXCEPT ![r] = "BLOCKED"]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, approvedByHuman, settledCount, refundedCount>>

ConfirmBooking(r) ==
    /\ reqState[r] = "APPROVED"
    /\ reqState' = [reqState EXCEPT ![r] = "CONFIRMED"]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, approvedByHuman, settledCount, refundedCount>>

SwapOutdoorToIndoorFallback(r) ==
    /\ reqState[r] = "CONFIRMED"
    /\ isOutdoor[r]
    /\ ~swappedToIndoor[r]
    /\ swappedToIndoor' = [swappedToIndoor EXCEPT ![r] = TRUE]
    /\ UNCHANGED <<reqState, hasPii, hasComplianceBlock, isOutdoor, approvedByHuman, settledCount, refundedCount>>

SettleRequest(r) ==
    /\ reqState[r] = "CONFIRMED"
    /\ settledCount[r] = 0
    /\ reqState' = [reqState EXCEPT ![r] = "SETTLED"]
    /\ settledCount' = [settledCount EXCEPT ![r] = 1]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, approvedByHuman, refundedCount>>

RefundRequest(r) ==
    /\ reqState[r] \in {"CONFIRMED", "SETTLED"}
    /\ refundedCount[r] = 0
    /\ reqState' = [reqState EXCEPT ![r] = "REFUNDED"]
    /\ refundedCount' = [refundedCount EXCEPT ![r] = 1]
    /\ UNCHANGED <<hasPii, hasComplianceBlock, isOutdoor, swappedToIndoor, approvedByHuman, settledCount>>

AllTerminalStutter ==
    /\ \A r \in Requests : reqState[r] \in TerminalStates
    /\ UNCHANGED vars

Next ==
    \/ \E r \in Requests :
        \/ PassPrivacyGate(r)
        \/ BlockAtPrivacyGate(r)
        \/ PassComplianceGate(r)
        \/ BlockAtComplianceGate(r)
        \/ PriceRequest(r)
        \/ SubmitForApproval(r)
        \/ ApproveRequest(r)
        \/ RejectRequest(r)
        \/ ConfirmBooking(r)
        \/ SwapOutdoorToIndoorFallback(r)
        \/ SettleRequest(r)
        \/ RefundRequest(r)
    \/ AllTerminalStutter

Spec == Init /\ [][Next]_vars

(* ---------- Safety Invariants ---------- *)

TypeInvariant ==
    /\ reqState \in [Requests -> States]
    /\ hasPii \in [Requests -> BOOLEAN]
    /\ hasComplianceBlock \in [Requests -> BOOLEAN]
    /\ isOutdoor \in [Requests -> BOOLEAN]
    /\ swappedToIndoor \in [Requests -> BOOLEAN]
    /\ approvedByHuman \in [Requests -> BOOLEAN]
    /\ settledCount \in [Requests -> 0..1]
    /\ refundedCount \in [Requests -> 0..1]

NoBypassOfPrivacyGate ==
    \A r \in Requests :
        hasPii[r] => reqState[r] \in {"DRAFT", "BLOCKED"}

NoBypassOfComplianceGate ==
    \A r \in Requests :
        hasComplianceBlock[r] => reqState[r] \in {"DRAFT", "PRIVACY_OK", "BLOCKED"}

NoUnapprovedSettlement ==
    \A r \in Requests :
        (reqState[r] \in {"APPROVED", "CONFIRMED", "SETTLED", "REFUNDED"} \/ settledCount[r] > 0)
            => approvedByHuman[r]

NoDoubleSettlementOrRefund ==
    \A r \in Requests :
        /\ settledCount[r] <= 1
        /\ refundedCount[r] <= 1
        /\ (reqState[r] = "SETTLED" => settledCount[r] = 1 /\ refundedCount[r] = 0)
        /\ (reqState[r] = "REFUNDED" => refundedCount[r] = 1)

SwapPreservesOutdoorSafety ==
    \A r \in Requests :
        swappedToIndoor[r] => (isOutdoor[r] /\ approvedByHuman[r] /\ reqState[r] \in {"CONFIRMED", "SETTLED", "REFUNDED"})

====
