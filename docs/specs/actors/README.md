---
title: basisbook 17대 액터별 핸드북 허브 (A01~A17)
description: '15대 비즈니스 액터(A01~A12·A15~A17)와 2대 운영 액터(A13~A14)의 역할·JWT RBAC·워크스페이스·유즈케이스 77건·API·금지 경계 개별 문서 색인'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# 17대 액터별 핸드북 허브 (`docs/specs/actors/`)

<!-- [왜] 69개 비즈니스 유즈케이스와 8개 운영 유즈케이스가 얽힌 복잡한 도메인을 역할(액터) 단위로 쪼개 각 담당자가 자기 워크스페이스·API·금지 경계만 3분 안에 파악할 수 있게 한다. -->
<!-- [동작] scripts/sync_actor_docs.py가 docs/use-cases/catalog.json, docs/runbooks/ops-use-cases.json, docs/specs/slices/catalog.json에서 17개 개별 핸드북과 본 색인을 자동 생성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 make verify-gates-and-tests. -->
<!-- [한계] 본 디렉터리의 모든 마크다운은 자동 생성 산출물이므로 수동 편집 대신 원본 카탈로그와 scripts/sync_actor_docs.py를 수정한 뒤 재생성한다. -->

> 상위 색인: [`docs/specs/README.md`](../README.md) · 수직 슬라이스 허브: [`docs/specs/slices/README.md`](../slices/README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 전체 `17`개 액터 · `77`건 유즈케이스(`69` 비즈니스 + `8` 운영)

## 1. 17대 액터별 전용 핸드북 목록 (`A01`~`A17`)

| 액터 | 클러스터 | 역할명 (핸드북 바로가기) | JWT RBAC | 워크스페이스 | 유즈케이스 | API |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| `A01` | `A01~A05` | [호텔 구매 · 객실 · 자재 담당자](a01-procurement-and-rooms.md) | `ops` | `/ops` | `9`건 | `9`건 |
| `A02` | `A01~A05` | [총지배인 · 전사 예산 결재자](a02-general-manager-and-budget-approver.md) | `ops` | `/ops` | `9`건 | `6`건 |
| `A03` | `A01~A05` | [식음료(F&B) · 연회 · 세일즈(OTA) 담당자](a03-fnb-banquet-and-ota-sales.md) | `ops` | `/ops` | `2`건 | `2`건 |
| `A04` | `A01~A05` | [컨시어지 · 제휴 상품 기획자](a04-concierge-and-partner-planner.md) | `ops` | `/partner` | `3`건 | `3`건 |
| `A05` | `A01~A05` | [사무 · 경영지원 · IT · FinOps 담당자](a05-office-it-and-finops.md) | `ops` | `/ops` | `3`건 | `4`건 |
| `A06` | `A06~A08` | [인사 · 노무 · 현장 인력 관리자](a06-hr-and-labor-manager.md) | `ops` | `/ops` | `4`건 | `4`건 |
| `A07` | `A06~A08` | [시설관리(FM) · 안전 · 에너지 관리자](a07-facility-safety-and-energy.md) | `ops` | `/ops` | `4`건 | `4`건 |
| `A08` | `A06~A08` | [신축 · 리모델링 · 실내건축 담당자](a08-construction-and-remodeling.md) | `ops` | `/ops` | `6`건 | `4`건 |
| `A09` | `A09~A10` | [자금 · 보험 · 리스 · 결제(Treasury) 담당자](a09-treasury-insurance-and-payments.md) | `ops` | `/ops` | `3`건 | `3`건 |
| `A10` | `A09~A10` | [소유주 · 자산운용 · 재무 · 세무 · 회계 담당자](a10-owner-valuation-tax-and-accounting.md) | `ops` | `/ops` | `6`건 | `6`건 |
| `A11` | `A11~A12` | [보안 · 개인정보 보호 책임자 · 내부 감사자](a11-security-privacy-and-internal-audit.md) | `audit` | `/audit` | `4`건 | `9`건 |
| `A12` | `A11~A12` | [외부 협업 15개 국가 전문자격사](a12-statutory-regulated-professionals.md) | `audit` | `/audit` | `3`건 | `5`건 |
| `A13` | `A13~A14` | [기준 데이터 팩 · 외곽 전처리 운영자](a13-data-pack-and-prestaging-operator.md) | `admin` | `/ops · CLI` | `3`건 | `0`건 |
| `A14` | `A13~A14` | [플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자](a14-platform-sre-and-release-operator.md) | `admin` | `/hub · CLI · GitHub Actions` | `5`건 | `0`건 |
| `A15` | `A15~A17` | [일반 소비자 · 워크인·온라인 구매 고객](a15-general-consumer-and-guest.md) | `shop` | `/shop` | `5`건 | `3`건 |
| `A16` | `A15~A17` | [전 품목 커머스 · 상품 기획(MD) · 소싱 담당자](a16-commerce-md-and-sourcing.md) | `ops` | `/ops` | `5`건 | `3`건 |
| `A17` | `A15~A17` | [연계 장소(VN-01~08) 파트너 · 입점 운영자](a17-linked-venue-partner.md) | `partner` | `/partner` | `3`건 | `2`건 |

## 2. 동기화 및 검증 명령

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_actor_docs.py --sync
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_actor_docs.py --check --json
```
