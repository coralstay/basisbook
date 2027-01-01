---
title: 03. 채널 게이트웨이 · 실시간 이벤트 버스
description: 'FastAPI, uvicorn, Pydantic 2, Typer, Rich, Redis Streams, Slack · Discord · Telegram 어댑터 및 httpx 외부 수집기'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 03. 채널 게이트웨이 · 실시간 이벤트 버스

<!-- [왜] 03. 채널 게이트웨이 · 실시간 이벤트 버스 영역의 기술 선택 근거(Why·Where·How·Limit)와 실제 코드 사용처를 단일 정본(catalog.json)과 1:1로 동기화한다. -->
<!-- [동작] scripts/generate_tech_stack_docs.py가 catalog.json에서 버전·역할·4축 근거·공식 문서·코드 경로를 렌더링한다. -->
<!-- [확인] python3 -B scripts/generate_tech_stack_docs.py --check. -->
<!-- [한계] 직접 편집 시 --check에서 불일치로 거부되므로 catalog.json 수정 후 재생성한다. -->

> 상위 허브: [`README.md`](README.md) · 정본: [`catalog.json`](catalog.json)

| 기술 | 버전 범위 | 분류 | 역할 | 주요 코드 경로 |
| :--- | :--- | :--- | :--- | :--- |
| FastAPI · uvicorn · Pydantic 2 | `fastapi>=0.115.0 / uvicorn>=0.32.0 / pydantic>=2.10.0` | 웹 게이트웨이 · 스키마 검증 | 웹 채팅·서버 전송 이벤트 스트리밍, OpenAPI 3.1 계약 자동 생성, 게이트웨이 입출력 스키마 강제 | [`pyproject.toml`](../../pyproject.toml) |
| Typer · Rich | `typer>=0.15.0 / rich>=13.9.0` | 명령줄 인터페이스 | 대화형 연구 질의, 수치 비교표 렌더링, 승인 응답용 명령줄 인터페이스 접점 | [`pyproject.toml`](../../pyproject.toml) |
| Redis Streams (redis-py) | `>=5.2.0,<6.0.0` | 실시간 이벤트 버스 | Temporal 워커와 웹·메신저 게이트웨이 간 실시간 진행·토큰·승인 이벤트 중계 및 재연결 재생 | [`pyproject.toml`](../../pyproject.toml) |
| slack-bolt · discord.py · python-telegram-bot · httpx | `slack-bolt>=1.22 / discord.py>=2.4 / ptb>=21.9 / httpx>=0.28` | 메신저 3종 · 외부 수집 | Slack·Discord·Telegram 봇 어댑터(승인 버튼·파일 업로드) 및 사설망 차단 외부 HTTP 스냅샷 수집기 | [`pyproject.toml`](../../pyproject.toml) |

## FastAPI · uvicorn · Pydantic 2 (`fastapi>=0.115.0 / uvicorn>=0.32.0 / pydantic>=2.10.0`)

- **역할**: 웹 채팅·서버 전송 이벤트 스트리밍, OpenAPI 3.1 계약 자동 생성, 게이트웨이 입출력 스키마 강제
- **왜 채택했는가 (Why)**: Pydantic 2 엄격 스키마(extra=forbid), OpenAPI 3.1 자동 생성, 비동기 ASGI 미들웨어 및 5대 로컬 워크스페이스 서빙을 단일 경량 스택으로 제공하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: 5단계 방어 미들웨어(413/429/401/428/422)와 55개 OpenAPI 경로를 로컬 127.0.0.1:8000에서 직접 서빙한다.
- **경계와 한계 (Limit)**: 단일 프로세스 메모리 기반 토큰 버킷을 사용하므로 다중 인스턴스 상용 확장 시 Cloud Armor WAF를 앞단에 배치한다.
- **공식 문서**: https://fastapi.tiangolo.com/
- **오픈소스 저장소**: https://github.com/fastapi/fastapi
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — fastapi, uvicorn, pydantic 선언
- **사용처 (Where)**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — ChannelGatewayPort 계약

## Typer · Rich (`typer>=0.15.0 / rich>=13.9.0`)

- **역할**: 대화형 연구 질의, 수치 비교표 렌더링, 승인 응답용 명령줄 인터페이스 접점
- **왜 채택했는가 (Why)**: 대화형 명령줄 연구 질의와 표 기반 비교 보고서 출력을 일관된 CLI UX로 제공하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: 표준 argparse 기반 basisbook CLI(serve/db/ref-packs)에 더해 channels 확장 시 Rich 표 렌더러를 결합한다.
- **경계와 한계 (Limit)**: 핵심 로컬 관리 CLI(basisbook.cli)는 외부 패키지 없이 동작하도록 표준 라이브러리 argparse를 기본으로 유지한다.
- **공식 문서**: https://typer.tiangolo.com/
- **오픈소스 저장소**: https://github.com/fastapi/typer
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — typer 및 rich 의존성 선언
- **사용처 (Where)**: [`src/basisbook/domain/models.py`](../../src/basisbook/domain/models.py) — ChannelKind.COMMAND_LINE 채널 정의

## Redis Streams (redis-py) (`>=5.2.0,<6.0.0`)

- **역할**: Temporal 워커와 웹·메신저 게이트웨이 간 실시간 진행·토큰·승인 이벤트 중계 및 재연결 재생
- **왜 채택했는가 (Why)**: 비동기 장기 워크플로 진행 이벤트와 승인 알림을 재연결 재생 가능한 경량 스트림으로 중계하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: EventBusPort 계약으로 소비자 그룹과 이벤트 ID 기반 재구독을 정의한다.
- **경계와 한계 (Limit)**: 현행 로컬 동기 HTTP 실행에서는 불필요하므로 storage 선택 의존성으로 분리해 운영 비용을 $0로 유지한다.
- **공식 문서**: https://redis.io/docs/latest/develop/data-types/streams/
- **오픈소스 저장소**: https://github.com/redis/redis-py
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — redis 비동기 클라이언트 선언
- **사용처 (Where)**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — EventBusPort 발행·구독 계약

## slack-bolt · discord.py · python-telegram-bot · httpx (`slack-bolt>=1.22 / discord.py>=2.4 / ptb>=21.9 / httpx>=0.28`)

- **역할**: Slack·Discord·Telegram 봇 어댑터(승인 버튼·파일 업로드) 및 사설망 차단 외부 HTTP 스냅샷 수집기
- **왜 채택했는가 (Why)**: 웹 외에 Slack·Discord·Telegram 3대 메신저에서 승인 버튼·파일 업로드를 동일 계약으로 연결하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: ChannelGatewayPort 뒤에서 각 메신저 SDK와 httpx 사설망 차단 수집기를 어댑터로 결합한다.
- **경계와 한계 (Limit)**: 외부 메신저 연동은 각 플랫폼 토큰·웹훅 서명 검증이 필수이며 로컬 기본 모드에서는 비활성 상태다.
- **공식 문서**: https://tools.slack.dev/bolt-python/
- **오픈소스 저장소**: https://github.com/slackapi/bolt-python
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — 메신저 3종 및 httpx 의존성 선언
- **사용처 (Where)**: [`src/basisbook/domain/models.py`](../../src/basisbook/domain/models.py) — ChannelKind.SLACK · DISCORD · TELEGRAM 정의
