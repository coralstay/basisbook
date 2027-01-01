---
title: basisbook 주간 서비스 운영 리포트 허브
description: '로컬 SQLite 3 실행 상태, 유휴 클라우드($0) 비용 경계, 공급망 및 운영 활동 주간 스냅샷 색인'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 주간 서비스 운영 리포트 허브 (`docs/ops-reports/`)

<!-- [왜] 로컬 실행 모드와 클라우드 유휴($0) 비용 경계, 공급망 상태, 주간 GitHub 운영 활동을 단일 스냅샷으로 축적해 drift와 비의도 과금을 조기에 탐지한다. -->
<!-- [동작] OPS_REPORT.md와 summary.json의 위치 및 scripts/generate_ops_report.py 검증 명령을 안내한다. -->
<!-- [확인] ~/githubs/bin/source-header lint --strict . 및 python3 -B scripts/generate_ops_report.py --check. -->
<!-- [한계] 클라우드(basisbook-coralstay)는 현재 유휴($0) 상태이므로 라이브 HTTPS Cloud Run 프로브는 클라우드 배포 활성화 시에만 측정된다. -->

> 상위 색인: [`docs/README.md`](../README.md) · SRE 운영 기준: [`docs/reference/SRE_OPERATIONS_STANDARD.md`](../reference/SRE_OPERATIONS_STANDARD.md)

## 1. 산출물 목록

| 파일 | 역할 |
| :--- | :--- |
| [`OPS_REPORT.md`](OPS_REPORT.md) | 주간 운영 상태·로컬/클라우드 비용 경계 요약 마크다운 |
| [`summary.json`](summary.json) | 운영 지표 정규화 JSON 스냅샷 (`docsync` 선택 수집기 연계) |
