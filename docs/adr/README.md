---
title: basisbook 아키텍처 결정 기록(ADR) 색인 및 작성 규약
description: 'basisbook 핵심 아키텍처·법규·데이터·로컬 저장소·API 정책 의사결정 기록(ADR-0001~0003) 색인 및 Why·How·Verify·Limit 작성 규약'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-02'
---

# 아키텍처 결정 기록 색인 (`docs/adr/`)

<!-- [왜] 핵심 기술·도메인·법규·배포 의사결정이 왜 그 선택으로 귀결되었는지 배경·원리·검증·한계를 영구 보존해 후속 변경 시 과거 맥락 유실과 되돌림 오류를 방지한다. -->
<!-- [동작] 작성 규약(Why·How·Verify·Limit 4단 구조 + 불변 번호 체계)과 확정 ADR 목록을 단일 색인으로 제공한다. -->
<!-- [확인] ~/githubs/bin/source-header lint --strict . 및 ~/githubs/bin/docsync check . --strict. -->
<!-- [한계] 기존 ADR은 사후 덮어쓰지 않고 신규 ADR로 대체(Superseded by) 관계를 명시한다. -->

> 상위 색인: [`docs/README.md`](../README.md) · 코드 연동 명세: [`docs/specs/README.md`](../specs/README.md)

## 1. 아키텍처 결정 기록 목록

| 번호 | 제목 | 상태 | 핵심 범위 |
| :---: | :--- | :---: | :--- |
| [`ADR-0001`](0001-architecture-and-control-layers.md) | 12계층 아키텍처 · Temporal/LangGraph 경계 · 수치 비교 3단계 분리 | 일부 대체(`ADR-0002`) | 함수형 코어·명령형 셸, 14개 `Protocol` 포트, `Decimal` 수치 계산 분리 |
| [`ADR-0002`](0002-master-decisions-and-v3-architecture.md) | 마스터 의사결정 정본(`D01~D32` · `O1~O4`) 및 v3.0 비순환 아키텍처 | **확정** | 11개 적대적 감사 결과, 15개 국가 전문자격사 경계, 개인정보 422 차단, 저작권 4등급, 로컬 우선 아키텍처 |
| [`ADR-0003`](0003-api-design-and-vpc-jwt-policy.md) | VPC mTLS·비대칭 JWT · TLA+ 선행 검증 · RFC 9457/9745 · 멱등성 · 커서/ETag · OpenAPI 3.1 정책(`D33~D38`) | **확정** | VPC mTLS + RFC 8725 JWT(`EdDSA`/`RS256`, 5분 TTL), TLA+ TLC 2모델 선행 반증(`29,677` 신규 상태), RFC 9457·9745·`Idempotency-Key` 400/409/422·커서·`ETag`/`412`·IETF `RateLimit` |

## 2. 신규 ADR 작성 규약

1. 파일명은 `NNNN-kebab-case-title.md` 4자리 순번으로 생성한다.
2. 반드시 **`Why(배경·문제) · How(원리·입출력) · Verify(검증 근거) · Limit(적용 경계·대가)`** 4단 구조를 포함한다.
3. 기존 결정을 변경할 때는 구 ADR을 삭제하지 않고 상단에 `Superseded by ADR-NNNN`을 명시한다.
