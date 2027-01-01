---
title: 04. 보안 가드레일 · 격리 실행 샌드박스
description: 'Microsoft Presidio 개인식별정보 마스킹과 Docker · gVisor 기반 격리 결정적 수치 계산 런타임'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 04. 보안 가드레일 · 격리 실행 샌드박스

<!-- [왜] 04. 보안 가드레일 · 격리 실행 샌드박스 영역의 기술 선택 근거(Why·Where·How·Limit)와 실제 코드 사용처를 단일 정본(catalog.json)과 1:1로 동기화한다. -->
<!-- [동작] scripts/generate_tech_stack_docs.py가 catalog.json에서 버전·역할·4축 근거·공식 문서·코드 경로를 렌더링한다. -->
<!-- [확인] python3 -B scripts/generate_tech_stack_docs.py --check. -->
<!-- [한계] 직접 편집 시 --check에서 불일치로 거부되므로 catalog.json 수정 후 재생성한다. -->

> 상위 허브: [`README.md`](README.md) · 정본: [`catalog.json`](catalog.json)

| 기술 | 버전 범위 | 분류 | 역할 | 주요 코드 경로 |
| :--- | :--- | :--- | :--- | :--- |
| Microsoft Presidio | `>=2.2.355,<3.0.0` | 개인식별정보 가드레일 | 모델 전송 전·출력 직전 개인식별정보 자동 탐지 및 마스킹 가드레일 | [`pyproject.toml`](../../pyproject.toml) |
| Docker SDK · gVisor (runsc) | `docker>=7.1.0,<8.0.0` | 격리 실행 샌드박스 | 네트워크 차단·읽기 전용 루트·비권한 사용자·자원 상한 조건의 일회성 수치 계산 컨테이너 실행 | [`pyproject.toml`](../../pyproject.toml) |

## Microsoft Presidio (`>=2.2.355,<3.0.0`)

- **역할**: 모델 전송 전·출력 직전 개인식별정보 자동 탐지 및 마스킹 가드레일
- **왜 채택했는가 (Why)**: 정규식 1차 차단 외에 비정형 텍스트 내 개인식별정보를 2차 탐지·마스킹해 모델 전송 전 유출을 방지하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: GuardrailPolicyPort 뒤에서 입력·출력 텍스트의 개인식별정보 엔티티를 마스킹한다.
- **경계와 한계 (Limit)**: 핵심 입구 차단(주민번호·계좌·카드·이메일·휴대전화 HTTP 422 비반사)은 외부 의존성 없이 순수 도메인 guard.py가 즉시 강제한다.
- **공식 문서**: https://microsoft.github.io/presidio/
- **오픈소스 저장소**: https://github.com/microsoft/presidio
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — presidio-analyzer 및 presidio-anonymizer 선언
- **사용처 (Where)**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — GuardrailPolicyPort 계약

## Docker SDK · gVisor (runsc) (`docker>=7.1.0,<8.0.0`)

- **역할**: 네트워크 차단·읽기 전용 루트·비권한 사용자·자원 상한 조건의 일회성 수치 계산 컨테이너 실행
- **왜 채택했는가 (Why)**: 신뢰할 수 없는 계산 스크립트를 네트워크 차단·읽기 전용 루트·비권한 컨테이너에서 격리 실행하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: SandboxExecutionPort 계약으로 일회성 컨테이너 자원 상한과 실행 시간 제한을 적용한다.
- **경계와 한계 (Limit)**: 현행 69개 유즈케이스는 모두 검증된 순수 Python Decimal 엔진으로 실행되므로 임의 코드 실행 샌드박스를 켜지 않아도 동작한다.
- **공식 문서**: https://gvisor.dev/docs/
- **오픈소스 저장소**: https://github.com/docker/docker-py
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — docker 파이썬 클라이언트 선언
- **사용처 (Where)**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — SandboxExecutionPort 격리 실행 계약
