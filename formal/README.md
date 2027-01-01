---
title: basisbook 정형명세 검증 허브 (Alloy · TLA+ · Z3)
description: '전 품목 커머스(CM-01~10, 반려동물·웰니스 포함)·연계 장소(VN-01~08 × 4속성) 관계 불변식(Alloy), 승인·정산·우천 대체 상태 머신(TLA+), 산술 보존식(Z3) 정형명세 허브'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# `basisbook` 정형명세 허브 (`formal/`)

<!-- [왜] 15대 비즈니스 액터와 상품 10군(CM-01~10: 반려동물·웰니스 독립 포함) × 연계 장소 8군(VN-01~08) × 4대 직교 속성에서 발생하는 수천 가지 조합 폭발과 승인·정산 우회 결함을 자연어 문서만으로는 빠짐없이 검증할 수 없으므로, settlebook/formal/ 규약을 따라 경량 정형명세를 독립 모델 체커로 사전 반증한다. -->
<!-- [동작] Alloy(관계·분류·규제 불변식 9건), TLA+ TLC(승인·개인정보·면책·우천 대체·정산·환불 상태 머신 불변식 6건), Z3(K-IFRS 1115 총액/순액 및 로스·부가가치세 산술 보존식)을 scripts/verify_formal_specs.py로 일괄 실행한다. -->
<!-- [확인] python3 -B scripts/verify_formal_specs.py --write-evidence 및 tests/unit/test_commerce_and_venue_engine.py(4,096조합 전수 대조). -->
<!-- [한계] 법령·세율 개정에 따른 상수 변경은 파이썬 코드·기준 팩에서 갱신하며, 본 디렉터리는 구조적 불변식과 상태 전이 안전성에 집중한다. -->

> 상위 문서 색인: [`docs/README.md`](../docs/README.md) · 수직 슬라이스 허브: [`docs/specs/slices/README.md`](../docs/specs/slices/README.md) · 커머스·장소 EARS 명세: [`docs/requirements/commerce-and-venue-srs.md`](../docs/requirements/commerce-and-venue-srs.md)

## 1. 정형명세 구성 (`settlebook/formal/` 패턴 + `basisbook` 확장)

| 정형 도구 | 명세 파일 | 검증 대상 | 핵심 불변식 (반례 `0`건 필수) |
| :--- | :--- | :--- | :--- |
| **Alloy 6** | [`alloy/CommerceAndVenueModel.als`](alloy/CommerceAndVenueModel.als) | 상품 `CM-01~10`(반려동물 `CM-09`·웰니스 `CM-10` 포함) × 장소 `VN-01~08` × 4대 직교 속성 관계·규제 조합 | 내부 `OPEX`/판매 재고 이중 계상 금지, 비전통주 온라인 배송 차단, **반려동물 동물용 의약품 차단**, **웰니스 질병치료·미허가 의료기기 차단**, 스파 의료행위 경계 차단, 실외 장소 우천 대체/환불 정책 강제, `K-IFRS 1115` 대리인 순액 인식, `BenchmarkOnly` 결제 차단, 일반 소비자 펫·웰니스 번들 충족성 증인 |
| **TLA+ (`tlc`)** | [`tla/CommerceApprovalAndSettlement.tla`](tla/CommerceApprovalAndSettlement.tla) · [`.cfg`](tla/CommerceApprovalAndSettlement.cfg) | 다중 액터 견적 -> 개인정보/면책 게이트 -> 승인 -> 확정/우천 대체 -> 정산/환불 상태 머신 | 개인정보 게이트 우회 불가, 규제 게이트 우회 불가, 미승인 정산 불가, 이중 정산·이중 환불 불가, 우천 대체 시 단일 예약 보존, 데드락 `0`건 |
| **Z3 (SMT)** | [`scripts/verify_formal_specs.py`](../scripts/verify_formal_specs.py) 내장 제약 검증 | `K-IFRS 1115` 본인 총액 대 대리인 순액 회계 보존, 로스율 단조성, 부가세 역산, **리파이낸싱 3중 제약 안전성(UC-50)**, **취득세 85% 최소납부세제 게이트(UC-51)**, **관광기금 한도 분할 보존(UC-49)** | `6/6 UNSAT` (반례 `0`건: `net_payout + commission == gross`, `binding <= min(LTV, DSCR, DebtYield)`, `net_tax >= 0.15 * base_tax > 0`, `eligible + overflow == requested`) |

## 2. 실행 명령

```bash
# Alloy + TLA+ (TLC) + Z3 일괄 기계 검증 및 원시 증거(docs/reports/raw/formal-verification.json) 갱신
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/verify_formal_specs.py --write-evidence
```
