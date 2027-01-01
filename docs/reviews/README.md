---
title: basisbook 주간 코드 리뷰 누적 아카이브 색인
description: 'GitHub Copilot CLI 기반 주간 증분 읽기 전용 코드 리뷰(weekly-copilot-review.yml) 누적 인덱스 및 운영 규약'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 주간 코드 리뷰 누적 아카이브 (`docs/reviews/`)

<!-- [왜] 매 Pull Request 리뷰 외에 주간 단위로 누적 변경분을 횡단 점검해 순수 코어 경계, 보안, 계약 호환, 중복 코드 누수를 조기에 포착한다. -->
<!-- [동작] 최신 리뷰 포인터(LATEST.md)와 weekly/ 하위 주간 리포트 보관 규약을 제공한다. -->
<!-- [확인] ~/githubs/bin/source-header lint --strict . 및 python3 -B scripts/weekly_copilot_review.py --check. -->
<!-- [한계] 주간 리뷰는 읽기 전용 분석만 수행하며 실제 수정은 개발자·에이전트가 별도 PR로 검증·병합한다. -->

> 상위 색인: [`docs/README.md`](../README.md) · 최신 리뷰: [`LATEST.md`](LATEST.md) · Copilot 리뷰 지침: [`.github/copilot-instructions.md`](../../.github/copilot-instructions.md)

## 1. 운영 규약

- 주간 리뷰 결과는 `docs/reviews/weekly/YYYY-MM-DD.md`에 누적하고 [`LATEST.md`](LATEST.md)가 최신 파일을 가리킨다.
- 리뷰 대상에서 자동 생성 리포트(`docs/reports/`, `docs/ops-reports/`, `docs/docsync/`), `references/`, `*.bak`는 제외한다.
