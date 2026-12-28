---
title: 04. 보안 가드레일 · 격리 실행 샌드박스
description: 'Microsoft Presidio 개인식별정보 마스킹과 Docker · gVisor 기반 격리 결정적 수치 계산 런타임'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2026-12-28'
---

# 04. 보안 가드레일 · 격리 실행 샌드박스

<!-- [왜] 04. 보안 가드레일 · 격리 실행 샌드박스 영역의 기술 선택 근거와 실제 코드 사용처를 단일 정본(catalog.json)과 1:1로 동기화한다. -->
<!-- [동작] scripts/generate_tech_stack_docs.py가 catalog.json에서 버전·역할·공식 문서·코드 경로를 렌더링한다. -->
<!-- [확인] python3 -B scripts/generate_tech_stack_docs.py --check. -->
<!-- [한계] 직접 편집 시 --check에서 불일치로 거부되므로 catalog.json 수정 후 재생성한다. -->

> 상위 허브: [`README.md`](README.md) · 정본: [`catalog.json`](catalog.json)

| 기술 | 버전 범위 | 분류 | 역할 | 주요 코드 경로 |
| :--- | :--- | :--- | :--- | :--- |
| Microsoft Presidio | `>=2.2.355,<3.0.0` | 개인식별정보 가드레일 | 모델 전송 전·출력 직전 개인식별정보 자동 탐지 및 마스킹 가드레일 | [`pyproject.toml`](../../pyproject.toml) |
| Docker SDK · gVisor (runsc) | `docker>=7.1.0,<8.0.0` | 격리 실행 샌드박스 | 네트워크 차단·읽기 전용 루트·비권한 사용자·자원 상한 조건의 일회성 수치 계산 컨테이너 실행 | [`pyproject.toml`](../../pyproject.toml) |

## Microsoft Presidio (`>=2.2.355,<3.0.0`)

- **역할**: 모델 전송 전·출력 직전 개인식별정보 자동 탐지 및 마스킹 가드레일
- **공식 문서**: https://microsoft.github.io/presidio/
- **오픈소스 저장소**: https://github.com/microsoft/presidio
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — presidio-analyzer 및 presidio-anonymizer 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — GuardrailPolicyPort 계약

## Docker SDK · gVisor (runsc) (`docker>=7.1.0,<8.0.0`)

- **역할**: 네트워크 차단·읽기 전용 루트·비권한 사용자·자원 상한 조건의 일회성 수치 계산 컨테이너 실행
- **공식 문서**: https://gvisor.dev/docs/
- **오픈소스 저장소**: https://github.com/docker/docker-py
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — docker 파이썬 클라이언트 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — SandboxExecutionPort 격리 실행 계약
