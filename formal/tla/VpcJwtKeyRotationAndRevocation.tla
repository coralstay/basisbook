---- MODULE VpcJwtKeyRotationAndRevocation ----
EXTENDS Naturals, FiniteSets

(*
 * basisbook VPC Asymmetric JWT + JWKS 3-Stage Overlap Key Rotation & RFC 8725 Security Model
 *
 * Grounded in:
 *   - RFC 8725 (JSON Web Token Best Current Practices: fixed alg, typ=at+jwt, strict iss/aud/exp)
 *   - RFC 8705 / SPIFFE mTLS workload binding inside a Virtual Private Cloud
 *   - ADR-0003 D33 & D34 (Zero-PII claims, strict tid & role RBAC, 60s JWKS cooldown)
 *
 * Verifies across arbitrary 3-stage overlap key rotations, cache sync delays, clock ticks,
 * and all adversarial token attack classes (HS256 confusion, alg=none, wrong typ, PII claim,
 * missing mTLS, forged EdDSA, wrong tenant, wrong role, expired token, revoked key):
 *   1. AtMostOneActiveKey: never more than one active signing key at once
 *   2. ZeroHostileTokenAccepted: every adversarial attack class is rejected (accepted = FALSE)
 *   3. NoExpiredOrRevokedAcceptance: every accepted legitimate token is unexpired & ACTIVE/SUNSET
 *   4. StrictTenantAndRoleIsolation: accepted requests belong strictly to TargetTenant + RequiredRole
 *   5. ZeroRotationFalseRejections: legitimate unexpired tokens never suffer false 401 during rotation
 *   6. Zero deadlocks across all reachable states
 *)

CONSTANTS Keys, Tenants, Roles, TargetTenant, RequiredRole, MaxClock

VARIABLES
    clock,
    keyPhase,
    gatewayJwksCache,
    jwksCooldown,
    issuedLegitTokens,
    acceptedValidCount,
    hostileTokenAccepted,
    expiredOrRevokedAccepted,
    crossTenantOrRoleAccepted,
    validActiveTokenRejected

vars == <<
    clock,
    keyPhase,
    gatewayJwksCache,
    jwksCooldown,
    issuedLegitTokens,
    acceptedValidCount,
    hostileTokenAccepted,
    expiredOrRevokedAccepted,
    crossTenantOrRoleAccepted,
    validActiveTokenRejected
>>

KeyPhases == {"UNPUBLISHED", "STAGING", "ACTIVE", "SUNSET", "REVOKED"}
AllowedAlg == "EdDSA"
AllowedTyp == "at+jwt"
AttackModes == {
    "ALG_HS256",
    "ALG_NONE",
    "WRONG_TYP",
    "PII_CLAIM",
    "NO_MTLS",
    "FORGED_SIG",
    "WRONG_TENANT",
    "WRONG_ROLE",
    "EXPIRED_TOKEN"
}

VerifyPasses(tok) ==
    /\ tok.mtlsBound = TRUE
    /\ tok.alg = AllowedAlg
    /\ tok.typ = AllowedTyp
    /\ tok.hasPii = FALSE
    /\ ~tok.isForged
    /\ tok.kid \in gatewayJwksCache
    /\ keyPhase[tok.kid] \in {"ACTIVE", "SUNSET"}
    /\ clock <= tok.exp
    /\ tok.tid = TargetTenant
    /\ tok.role = RequiredRole

Init ==
    /\ clock = 0
    /\ \E initialKey \in Keys :
        /\ keyPhase = [k \in Keys |-> IF k = initialKey THEN "ACTIVE" ELSE "UNPUBLISHED"]
        /\ gatewayJwksCache = {initialKey}
    /\ jwksCooldown = 0
    /\ issuedLegitTokens = {}
    /\ acceptedValidCount = 0
    /\ hostileTokenAccepted = FALSE
    /\ expiredOrRevokedAccepted = FALSE
    /\ crossTenantOrRoleAccepted = FALSE
    /\ validActiveTokenRejected = FALSE

\* Phase 1: publish next public key to JWKS (STAGING) BEFORE signing any token with it.
StageNewKey(k) ==
    /\ keyPhase[k] = "UNPUBLISHED"
    /\ keyPhase' = [keyPhase EXCEPT ![k] = "STAGING"]
    /\ UNCHANGED <<
        clock, gatewayJwksCache, jwksCooldown, issuedLegitTokens, acceptedValidCount,
        hostileTokenAccepted, expiredOrRevokedAccepted, crossTenantOrRoleAccepted, validActiveTokenRejected
       >>

\* Gateway refreshes JWKS cache (respecting anti-stampede cooldown) with STAGING/ACTIVE/SUNSET keys.
GatewaySyncJwks ==
    /\ jwksCooldown = 0
    /\ LET published == {k \in Keys : keyPhase[k] \in {"STAGING", "ACTIVE", "SUNSET"}}
       IN
       /\ gatewayJwksCache /= published
       /\ gatewayJwksCache' = published
       /\ jwksCooldown' = 1
    /\ UNCHANGED <<
        clock, keyPhase, issuedLegitTokens, acceptedValidCount,
        hostileTokenAccepted, expiredOrRevokedAccepted, crossTenantOrRoleAccepted, validActiveTokenRejected
       >>

\* Phase 2: activate STAGING key ONLY AFTER gateway JWKS cache contains it; demote previous ACTIVE to SUNSET.
ActivateStagedKey(kNew) ==
    /\ keyPhase[kNew] = "STAGING"
    /\ kNew \in gatewayJwksCache
    /\ keyPhase' = [k \in Keys |->
            IF k = kNew THEN "ACTIVE"
            ELSE IF keyPhase[k] = "ACTIVE" THEN "SUNSET"
            ELSE keyPhase[k]
       ]
    /\ UNCHANGED <<
        clock, gatewayJwksCache, jwksCooldown, issuedLegitTokens, acceptedValidCount,
        hostileTokenAccepted, expiredOrRevokedAccepted, crossTenantOrRoleAccepted, validActiveTokenRejected
       >>

\* Phase 3: revoke SUNSET key ONLY AFTER every legitimate token signed with it has expired (overlap window).
RevokeExpiredSunsetKey(kOld) ==
    /\ keyPhase[kOld] = "SUNSET"
    /\ \A tok \in issuedLegitTokens : tok.kid = kOld => clock > tok.exp
    /\ keyPhase' = [keyPhase EXCEPT ![kOld] = "REVOKED"]
    /\ UNCHANGED <<
        clock, gatewayJwksCache, jwksCooldown, issuedLegitTokens, acceptedValidCount,
        hostileTokenAccepted, expiredOrRevokedAccepted, crossTenantOrRoleAccepted, validActiveTokenRejected
       >>

\* IdP mints a short-lived legitimate EdDSA at+jwt token (TTL = 1 tick <= 5 min) using the ACTIVE key.
IssueLegitimateToken(k, tid, role) ==
    /\ keyPhase[k] = "ACTIVE"
    /\ Cardinality(issuedLegitTokens) < 3
    /\ LET tok == [
            kid |-> k,
            alg |-> AllowedAlg,
            typ |-> AllowedTyp,
            tid |-> tid,
            role |-> role,
            hasPii |-> FALSE,
            mtlsBound |-> TRUE,
            isForged |-> FALSE,
            exp |-> clock + 1
       ]
       IN
       /\ tok \notin issuedLegitTokens
       /\ issuedLegitTokens' = issuedLegitTokens \cup {tok}
    /\ UNCHANGED <<
        clock, keyPhase, gatewayJwksCache, jwksCooldown, acceptedValidCount,
        hostileTokenAccepted, expiredOrRevokedAccepted, crossTenantOrRoleAccepted, validActiveTokenRejected
       >>

\* Verifier evaluates an issued legitimate token against all gates and checks for false 401 rejections.
VerifyLegitimateToken(tok) ==
    /\ tok \in issuedLegitTokens
    /\ LET ok == VerifyPasses(tok)
           expectedValid ==
            /\ clock <= tok.exp
            /\ keyPhase[tok.kid] \in {"ACTIVE", "SUNSET"}
            /\ tok.tid = TargetTenant
            /\ tok.role = RequiredRole
       IN
       /\ acceptedValidCount' = IF ok /\ acceptedValidCount < 2 THEN acceptedValidCount + 1 ELSE acceptedValidCount
       /\ expiredOrRevokedAccepted' = (expiredOrRevokedAccepted \/ (ok /\ (clock > tok.exp \/ keyPhase[tok.kid] \notin {"ACTIVE", "SUNSET"})))
       /\ crossTenantOrRoleAccepted' = (crossTenantOrRoleAccepted \/ (ok /\ (tok.tid /= TargetTenant \/ tok.role /= RequiredRole)))
       /\ validActiveTokenRejected' = (validActiveTokenRejected \/ (~ok /\ expectedValid))
    /\ UNCHANGED <<clock, keyPhase, gatewayJwksCache, jwksCooldown, issuedLegitTokens, hostileTokenAccepted>>

\* Adversary probes every RFC 8725 / VPC attack vector directly against the verifier at any rotation/clock state.
ProbeAdversarialToken(k, mode) ==
    /\ LET altTenant == CHOOSE t \in Tenants : t /= TargetTenant
           altRole == CHOOSE r \in Roles : r /= RequiredRole
           attackTok == [
               kid |-> k,
               alg |-> IF mode = "ALG_HS256" THEN "HS256" ELSE IF mode = "ALG_NONE" THEN "none" ELSE AllowedAlg,
               typ |-> IF mode = "WRONG_TYP" THEN "refresh+jwt" ELSE AllowedTyp,
               tid |-> IF mode = "WRONG_TENANT" THEN altTenant ELSE TargetTenant,
               role |-> IF mode = "WRONG_ROLE" THEN altRole ELSE RequiredRole,
               hasPii |-> (mode = "PII_CLAIM"),
               mtlsBound |-> (mode /= "NO_MTLS"),
               isForged |-> (mode \in {"ALG_HS256", "ALG_NONE", "FORGED_SIG"}),
               exp |-> IF mode = "EXPIRED_TOKEN" THEN (IF clock = 0 THEN 0 ELSE clock - 1) ELSE clock + 1
           ]
           isTrulyExpired == (mode = "EXPIRED_TOKEN" /\ clock > 0)
           isAttack == (mode /= "EXPIRED_TOKEN") \/ isTrulyExpired
       IN
       /\ isAttack
       /\ hostileTokenAccepted' = (hostileTokenAccepted \/ VerifyPasses(attackTok))
    /\ UNCHANGED <<
        clock, keyPhase, gatewayJwksCache, jwksCooldown, issuedLegitTokens,
        acceptedValidCount, expiredOrRevokedAccepted, crossTenantOrRoleAccepted, validActiveTokenRejected
       >>

\* Advance logical clock (expiring old tokens and resetting JWKS cooldown).
AdvanceClock ==
    /\ clock < MaxClock
    /\ clock' = clock + 1
    /\ jwksCooldown' = 0
    /\ UNCHANGED <<
        keyPhase, gatewayJwksCache, issuedLegitTokens, acceptedValidCount,
        hostileTokenAccepted, expiredOrRevokedAccepted, crossTenantOrRoleAccepted, validActiveTokenRejected
       >>

StutterAtHorizon ==
    /\ clock = MaxClock
    /\ UNCHANGED vars

Next ==
    \/ \E k \in Keys : StageNewKey(k)
    \/ GatewaySyncJwks
    \/ \E k \in Keys : ActivateStagedKey(k)
    \/ \E k \in Keys : RevokeExpiredSunsetKey(k)
    \/ \E k \in Keys, tid \in Tenants, role \in Roles : IssueLegitimateToken(k, tid, role)
    \/ \E tok \in issuedLegitTokens : VerifyLegitimateToken(tok)
    \/ \E k \in Keys, mode \in AttackModes : ProbeAdversarialToken(k, mode)
    \/ AdvanceClock
    \/ StutterAtHorizon

Spec == Init /\ [][Next]_vars

(* ---- Safety Invariants ---- *)

TypeOK ==
    /\ clock \in 0..MaxClock
    /\ keyPhase \in [Keys -> KeyPhases]
    /\ gatewayJwksCache \in SUBSET Keys
    /\ jwksCooldown \in 0..1
    /\ acceptedValidCount \in 0..2
    /\ hostileTokenAccepted \in BOOLEAN
    /\ expiredOrRevokedAccepted \in BOOLEAN
    /\ crossTenantOrRoleAccepted \in BOOLEAN
    /\ validActiveTokenRejected \in BOOLEAN

AtMostOneActiveKey ==
    Cardinality({k \in Keys : keyPhase[k] = "ACTIVE"}) <= 1

ZeroHostileTokenAccepted ==
    ~hostileTokenAccepted

NoExpiredOrRevokedAcceptance ==
    ~expiredOrRevokedAccepted

StrictTenantAndRoleIsolation ==
    ~crossTenantOrRoleAccepted

ZeroRotationFalseRejections ==
    ~validActiveTokenRejected

====
