# ---
# title: basisbook.api
# description: 'Google Cloud Run v2 배포용 FastAPI HTTP 셸, 토큰 버킷 속도 제한·보안 헤더·요청 크기 방어 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 외부 의존성 0개 순수 도메인 코어(src/basisbook/domain/)를 건드리지 않고,
#   Cloud Run v2에서 HTTPS API로 가견적·호텔 운영·예산 최적화·리모델링·7종 파일 파싱을 안전하게 노출한다.
# [동작] 입력: HTTP 요청 -> 처리: security 방어선 -> schemas 검증 -> domain 순수 함수 호출 -> 출력: JSON 응답.
# [확인] tests/unit/test_api_security.py 및 컨테이너 통합 테스트.
# [한계] 인메모리 토큰 버킷은 Cloud Run 인스턴스 단위이며 다중 인스턴스 상용 트래픽에서는 Valkey·Cloud Armor와 병행한다.

"""FastAPI HTTP imperative shell and defense-in-depth middleware package for basisbook."""

from __future__ import annotations
