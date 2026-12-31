---
title: 03. 채널 게이트웨이 · 실시간 이벤트 버스
description: 'FastAPI, uvicorn, Pydantic 2, Typer, Rich, Redis Streams, Slack · Discord · Telegram 어댑터 및 httpx 외부 수집기'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 03. 채널 게이트웨이 · 실시간 이벤트 버스

<!-- [왜] 03. 채널 게이트웨이 · 실시간 이벤트 버스 영역의 기술 선택 근거와 실제 코드 사용처를 단일 정본(catalog.json)과 1:1로 동기화한다. -->
<!-- [동작] scripts/generate_tech_stack_docs.py가 catalog.json에서 버전·역할·공식 문서·코드 경로를 렌더링한다. -->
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
- **공식 문서**: https://fastapi.tiangolo.com/
- **오픈소스 저장소**: https://github.com/fastapi/fastapi
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — fastapi, uvicorn, pydantic 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — ChannelGatewayPort 계약

## Typer · Rich (`typer>=0.15.0 / rich>=13.9.0`)

- **역할**: 대화형 연구 질의, 수치 비교표 렌더링, 승인 응답용 명령줄 인터페이스 접점
- **공식 문서**: https://typer.tiangolo.com/
- **오픈소스 저장소**: https://github.com/fastapi/typer
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — typer 및 rich 의존성 선언
- **사용처**: [`src/basisbook/domain/models.py`](../../src/basisbook/domain/models.py) — ChannelKind.COMMAND_LINE 채널 정의

## Redis Streams (redis-py) (`>=5.2.0,<6.0.0`)

- **역할**: Temporal 워커와 웹·메신저 게이트웨이 간 실시간 진행·토큰·승인 이벤트 중계 및 재연결 재생
- **공식 문서**: https://redis.io/docs/latest/develop/data-types/streams/
- **오픈소스 저장소**: https://github.com/redis/redis-py
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — redis 비동기 클라이언트 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — EventBusPort 발행·구독 계약

## slack-bolt · discord.py · python-telegram-bot · httpx (`slack-bolt>=1.22 / discord.py>=2.4 / ptb>=21.9 / httpx>=0.28`)

- **역할**: Slack·Discord·Telegram 봇 어댑터(승인 버튼·파일 업로드) 및 사설망 차단 외부 HTTP 스냅샷 수집기
- **공식 문서**: https://tools.slack.dev/bolt-python/
- **오픈소스 저장소**: https://github.com/slackapi/bolt-python
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — 메신저 3종 및 httpx 의존성 선언
- **사용처**: [`src/basisbook/domain/models.py`](../../src/basisbook/domain/models.py) — ChannelKind.SLACK · DISCORD · TELEGRAM 정의
