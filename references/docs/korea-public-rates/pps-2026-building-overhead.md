---
title: 조달청 2026년 건축공사 원가계산 제비율 적용기준 스냅샷
description: '조달청 2026년 건축공사 제비율 산정 구조(사회보험료율 · 산업안전보건관리비 · 일반관리비 · 재료비 제외 이윤) 요약 스냅샷'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 조달청 2026년 건축공사 원가계산 제비율 적용기준 스냅샷

<!-- [왜] 호텔 리모델링 적산 공식(재료비 제외 이윤 · 2026 사회보험료 · 간접노무비)의 공신력 출처와 산정 기준액을 프로젝트 내부에 보존한다. -->
<!-- [동작] 항목별 산정 기준액, 2026년 개정 요율, 민간 준용 시 유의사항을 정리한다. -->
<!-- [확인] src/basisbook/domain/remodeling/composite_unit_price.py 및 TEST-106 단위 테스트. -->
<!-- [한계] 간접노무비율·기타경비율·안전관리비율은 공사 규모와 입찰공고일에 따라 달라지므로 실발주 시 최신 조달청 엑셀표로 덮어쓴다. -->

- **저작권 등급**: `Public-Domain-KR-Copyright-Art7` (대한민국 저작권법 제7조 보호 제외 국가기관 행정 공표 기준 요약; 원공표 기준의 권리는 원공표 기관 기준을 따르며 최신 제비율표는 조달청 원문에서 확인)
- **공표 기관**: 조달청 시설공사 원가계산 제비율 적용기준 (`https://www.pps.go.kr/`)
- **주요 2026년 개정 요율 (2026-01-01 적용)**:
  - **건강보험료율**: 직접노무비의 `3.595%` (2025년 `3.545%`에서 상향)
  - **국민연금보험료율**: 직접노무비의 `4.75%` (2025년 `4.5%`에서 상향)
  - **노인장기요양보험료율**: 건강보험료의 `13.14%` (2025년 `12.95%`에서 상향)

| 비목 | 산정 기준액 | 코드 반영 규칙 |
| :--- | :--- | :--- |
| **간접노무비** | 직접노무비 | `direct_labor_krw * indirect_labor_rate_percent / 100` |
| **산업안전보건관리비** | 재료비 + 직접노무비 (+ 관급자재) | `(direct_material_krw + direct_labor_krw) * industrial_safety_rate_percent / 100` |
| **기타경비** | 재료비 + 총노무비 | `(direct_material_krw + total_labor_krw) * other_expense_rate_percent / 100` |
| **일반관리비** | 순공사원가 (재료비 + 노무비 + 경비) | 소규모 5억 미만 국가계약 상한 `8%`, `PpsConstructionOverheadPolicy` 파라미터 |
| **이윤** | **노무비 + 경비 + 일반관리비 (재료비 제외)** | `(total_labor_krw + total_expense_krw + general_admin_krw) * profit_rate_percent / 100` |
| **부가가치세** | 공급가액 (순공사원가 + 일반관리비 + 이윤) | `10%`, 최종 총액은 지정 절사 단위(`1,000원`) 절사 |
