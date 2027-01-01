#!/usr/bin/env python3
# ---
# title: scripts.sync_actor_docs
# description: '17대 비즈니스·운영 액터(A01~A17)별 개별 핸드북(docs/specs/actors/)을 유즈케이스·슬라이스·API 정책 정본에서 자동 생성·드리프트 검증하는 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-02'
# updated_date: '2027-01-02'
# ---
# [왜] basisbook은 17대 액터, 69개 비즈니스 유즈케이스, 8개 운영 유즈케이스, 5대 워크스페이스, 5대 JWT 역할이 얽혀 있어
#   단일 전체 명세만으로는 특정 역할의 진입 경로·허용 API·금지 경계를 빠르게 파악하기 어렵다. 액터별 전용 문서를 정본에서 자동 생성해 드리프트를 차단한다.
# [동작] 입력: docs/use-cases/catalog.json, docs/runbooks/ops-use-cases.json, docs/specs/slices/catalog.json ->
#   처리: 17개 액터별 역할·JWT RBAC·워크스페이스·담당 유즈케이스·허용 API·연결 슬라이스·금지 경계 조립 및 18개 마크다운 생성/대조 ->
#   출력: docs/specs/actors/{README.md, a01~a17-*.md} 동기화 또는 --check 시 PASS/FAIL 및 JSON 보고.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_actor_docs.py --check --json 및 scripts/test_sync_actor_docs.py.
# [한계] 액터-유즈케이스-라우트 바인딩의 코드 AST 지문 잠금은 scripts/sync_use_cases.py가 담당하며 본 스크립트는 액터별 리빙 문서 정합성을 보증한다.

"""Deterministic 17-actor handbook generator and drift checker for docs/specs/actors/."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
ACTORS_DIR_REL = Path("docs/specs/actors")
BIZ_CATALOG_REL = Path("docs/use-cases/catalog.json")
OPS_CATALOG_REL = Path("docs/runbooks/ops-use-cases.json")
SLICE_CATALOG_REL = Path("docs/specs/slices/catalog.json")
DOC_DATE = "2027-01-02"


@dataclass(frozen=True, slots=True)
class ActorProfileMeta:
    """Static governance metadata binding each actor to its cluster, RBAC scope, workspace, and prohibitions."""

    actor_id: str
    slug: str
    cluster_code: str
    jwt_role: str
    workspace_path: str
    http_contract_note: str
    prohibited_boundaries: tuple[str, ...]


ACTOR_PROFILES: dict[str, ActorProfileMeta] = {
    "A01": ActorProfileMeta(
        actor_id="A01",
        slug="a01-procurement-and-rooms",
        cluster_code="A01~A05",
        jwt_role="ops",
        workspace_path="/ops",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` · 기준 팩 `ETag`/`If-Match`",
        prohibited_boundaries=(
            "PDF·XML·HTML 원본 파일을 코어 파서에 직접 반입 금지 (`HTTP 415` Fail-Closed 차단).",
            "공급처 견적 파일 내 담당자 실명·휴대전화·이메일·계좌번호 반입 금지 (`HTTP 422` 비반사 차단).",
            "유효기간 만료 견적 단가나 증빙 누락 항목을 사람 승인 없이 확정 단가로 채택 금지.",
        ),
    ),
    "A02": ActorProfileMeta(
        actor_id="A02",
        slug="a02-general-manager-and-budget-approver",
        cluster_code="A01~A05",
        jwt_role="ops",
        workspace_path="/ops",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Scenario-Name` · `X-Basisbook-Notice-Ack`",
        prohibited_boundaries=(
            "법정 증빙 없는 희망 구매 항목을 `P0` 필수 예산으로 위장 등록 금지 (자동 `P1` 강등).",
            "예산 상한 초과 또는 미근거 경고가 포함된 가견적을 사람 검토 기록 없이 실행 승인 금지.",
            "타 테넌트 계산 이력(`run_id`) 비교·열람 금지 (`JWT tid` 격리 `HTTP 404` 차단).",
        ),
    ),
    "A03": ActorProfileMeta(
        actor_id="A03",
        slug="a03-fnb-banquet-and-ota-sales",
        cluster_code="A01~A05",
        jwt_role="ops",
        workspace_path="/ops",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack`",
        prohibited_boundaries=(
            "식자재 손실률(로스율)과 OTA 수수료·할인 정산 비용을 누락한 총액 기준 마진 과대계상 금지.",
            "고객 예약자 개인정보(성명·연락처·카드번호)를 연회·채널 실적 입력 본문에 포함 금지 (`HTTP 422`).",
            "주류 판매 시 전통주 외 온라인 통신판매 배송 허용으로 오판정 금지.",
        ),
    ),
    "A04": ActorProfileMeta(
        actor_id="A04",
        slug="a04-concierge-and-partner-planner",
        cluster_code="A01~A05",
        jwt_role="ops",
        workspace_path="/partner",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack`",
        prohibited_boundaries=(
            "외부 제휴사 수수료형(`agent_commission`) 판매 금액을 당사 총매출로 오인식 금지 (`K-IFRS 1115`).",
            "유료 고객 알선·소개 수수료를 15개 국가 전문자격사 영역으로 확장 금지 (`paid_referral_prohibited`).",
            "우천 취약 실외 제휴 상품을 실내 대체 장소나 환불 규칙 없이 확정 판매 금지.",
        ),
    ),
    "A05": ActorProfileMeta(
        actor_id="A05",
        slug="a05-office-it-and-finops",
        cluster_code="A01~A05",
        jwt_role="ops",
        workspace_path="/ops",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack`",
        prohibited_boundaries=(
            "구독 과금 비교·정보보호 점검 입력에 실제 API 키·시크릿·계정 비밀번호 포함 금지 (`gitleaks` 및 비반사 차단).",
            "정보보호 필수 법정 항목을 단순 선택 비용(`P1`)으로 하향 분류 금지.",
            "클라우드 유휴 비용 가드레일(월 15,000 KRW)을 초과하는 상시 리소스 구성을 승인 없이 적용 금지.",
        ),
    ),
    "A06": ActorProfileMeta(
        actor_id="A06",
        slug="a06-hr-and-labor-manager",
        cluster_code="A06~A08",
        jwt_role="ops",
        workspace_path="/ops",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` · 2027 사회보험 기준 팩 연동",
        prohibited_boundaries=(
            "개별 근로자의 채용·승진·징계·해고·인사평가 판정에 API 사용 영구 금지 (AI 기본법 고영향 AI `HTTP 422`).",
            "근로자 실명·주민등록번호·급여 계좌번호 반입 금지 (직군·인원수 단위 익명 집계만 허용).",
            "산출 결과를 공인노무사 법정 의견서나 근로계약서 대체 문서로 발행 금지 (`ComplianceGuardedArtifact` 면책 필수).",
        ),
    ),
    "A07": ActorProfileMeta(
        actor_id="A07",
        slug="a07-facility-safety-and-energy",
        cluster_code="A06~A08",
        jwt_role="ops",
        workspace_path="/ops",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack`",
        prohibited_boundaries=(
            "6대+ 법정 안전점검(소방·승강기·전기·기계설비·레지오넬라 수질·실내공기질)의 `P0` 바닥원가 삭감 금지.",
            "생애주기비용(LCC) 시뮬레이션에서 초기 공사비만 반영해 유지·교체·에너지 비용 누락 금지.",
            "법정 안전진단 결과서·소방점검표 등 국가 자격사 고유 서류 명칭 사용 금지.",
        ),
    ),
    "A08": ActorProfileMeta(
        actor_id="A08",
        slug="a08-construction-and-remodeling",
        cluster_code="A06~A08",
        jwt_role="ops",
        workspace_path="/ops",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` · 지자체 조례 기준 팩 연동",
        prohibited_boundaries=(
            "건축사 설계도서·구조안전확인서·감정평가서 등 법정 금지 명칭을 출력 제목에 삽입 금지 (`HTTP 422`).",
            "지자체 조례 미검증 지역의 하수도원인자부담금·부설주차장 산정치를 전문가 확인 없이 확정 사업비로 사용 금지.",
            "경미한 공사 면허 예외 기준(5,000만/1,500만·6대 안전공종)을 초과하는 공사를 무면허 시공 대상으로 분류 금지.",
        ),
    ),
    "A09": ActorProfileMeta(
        actor_id="A09",
        slug="a09-treasury-insurance-and-payments",
        cluster_code="A09~A10",
        jwt_role="ops",
        workspace_path="/ops",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack`",
        prohibited_boundaries=(
            "개인 신용정보·개인 대출 심사 목적 호출 영구 금지 (법인·사업자 시뮬레이션 전용, 고영향 AI `HTTP 422`).",
            "금융상품 비교 출력을 보험설계사·금융투자업자 청약 권유나 확정 대출 승인으로 표시 금지.",
            "실제 카드번호·계좌번호·결제 정산 원장 내 고객 개인정보 반입 금지.",
        ),
    ),
    "A10": ActorProfileMeta(
        actor_id="A10",
        slug="a10-owner-valuation-tax-and-accounting",
        cluster_code="A09~A10",
        jwt_role="ops",
        workspace_path="/ops",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack`",
        prohibited_boundaries=(
            "가치평가·세무·K-IFRS 브리지 결과를 감정평가서·세무조정계산서·감사보고서 명칭으로 발행 금지 (`HTTP 422`).",
            "이진 부동소수점(`float`) 반올림을 이용한 세액·리파이낸싱 한도 산출 금지 (`Decimal` 및 Z3 보존식 준수).",
            "공인회계사·세무사·감정평가사·변호사 최종 검토 전 단계의 참고 시뮬레이션을 법정 신고서로 제출 금지.",
        ),
    ),
    "A11": ActorProfileMeta(
        actor_id="A11",
        slug="a11-security-privacy-and-internal-audit",
        cluster_code="A11~A12",
        jwt_role="audit",
        workspace_path="/audit",
        http_contract_note="`Bearer JWT(audit)` · 읽기 전용 커서 조회(`limit<=100`, `cursor`, `Link: rel=\"next\"`)",
        prohibited_boundaries=(
            "추가 전용 감사 해시 원장(`audit_evidence_entries`)의 수정·삭제 요청 영구 금지 (무결성 체인 불변).",
            "타 테넌트(`tid`)의 감사 해시나 계산 이력 교차 조회 금지 (`JWT tid` 격리 `HTTP 404`).",
            "감사 로그·오류 응답(`application/problem+json`)에 원시 개인정보·토큰·비밀값 반사 허용 금지.",
        ),
    ),
    "A12": ActorProfileMeta(
        actor_id="A12",
        slug="a12-statutory-regulated-professionals",
        cluster_code="A11~A12",
        jwt_role="audit",
        workspace_path="/audit",
        http_contract_note="`Bearer JWT(audit)` · `GET /api/v1/compliance/notice` · 해시 원장 및 인쇄(`@media print`) 검토",
        prohibited_boundaries=(
            "15개 국가 전문자격사 법정 고유 업무를 `basisbook` 자동 출력으로 대체 금지 (검토용 참고 산출물 한정).",
            "유료 고객 알선·소개 수수료 수취 연계 금지 (`paid_referral_prohibited=true`).",
            "기준 데이터 시행일 만료(`EXPIRED_BLOCKED`) 상태에서 사전 승인 없이 검토 종결 금지.",
        ),
    ),
    "A13": ActorProfileMeta(
        actor_id="A13",
        slug="a13-data-pack-and-prestaging-operator",
        cluster_code="A13~A14",
        jwt_role="admin",
        workspace_path="/ops · CLI",
        http_contract_note="`Bearer JWT(admin)` · `POST /api/v1/ref-packs` · `PATCH /api/v1/ref-packs/{pack_id}` (`ETag`/`If-Match` `412`)",
        prohibited_boundaries=(
            "외부 웹사이트 HTML 무단 스크래핑(`--docs`) 및 저작권 4등급 외 비허용 원문 커밋 금지 (`ADR-0002 D25`).",
            "사람 서명 검수(`pre_staging_gate.py`) 없이 PDF·비정형 문서를 코어 저장소로 직접 반입 금지.",
            "기준 팩 동시 갱신 시 구버전 `ETag`로 최신 기준 팩을 무단 덮어쓰기 금지 (`HTTP 412 Precondition Failed`).",
        ),
    ),
    "A14": ActorProfileMeta(
        actor_id="A14",
        slug="a14-platform-sre-and-release-operator",
        cluster_code="A13~A14",
        jwt_role="admin",
        workspace_path="/hub · CLI · GitHub Actions",
        http_contract_note="서명 커밋(`-S`) · 무우회 규칙셋(`bypass_actors: []`) · WIF 3계정 최소 권한 · TLA+/Z3 CI 게이트",
        prohibited_boundaries=(
            "`gh pr merge --admin`, `main` 직접 푸시, `--force` 푸시, 필수 CI 검사 우회 영구 금지.",
            "`google_vpc_access_connector`, GPU, GKE 노드풀 등 월 `$10` 비용 가드레일 위반 리소스 추가 금지.",
            "CI 비정상 종료 감지 시 로컬 로그 아카이브(`~/.local/bin/ci-log-archive`) 선행 저장 없이 원인 분석·재실행 금지.",
        ),
    ),
    "A15": ActorProfileMeta(
        actor_id="A15",
        slug="a15-general-consumer-and-guest",
        cluster_code="A15~A17",
        jwt_role="shop",
        workspace_path="/shop",
        http_contract_note="`Bearer JWT(shop)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` (원가·사내 마진 비노출)",
        prohibited_boundaries=(
            "사내 운영(`/ops`), 감사 원장(`/audit`), 기준 팩 수정(`POST/PATCH /api/v1/ref-packs`) 호출 차단 (`HTTP 403`).",
            "비전통주 온라인 통신판매 배송, 동물용 의약품, 질병 치료 표방 웰니스·의료 스파 결제 시나리오 차단 (Alloy 6 9/9 증명).",
            "결제·예약 입력에 개인식별정보(주민번호·카드번호·휴대전화·이메일) 전송 금지 (`HTTP 422` 비반사 차단).",
        ),
    ),
    "A16": ActorProfileMeta(
        actor_id="A16",
        slug="a16-commerce-md-and-sourcing",
        cluster_code="A15~A17",
        jwt_role="ops",
        workspace_path="/ops",
        http_contract_note="`Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack`",
        prohibited_boundaries=(
            "내부 소모품(`OPEX`)과 판매용 재고 상품(`retail_merchandise`)을 동일 원가 트랙에 이중 계상 금지 (Alloy 6 불변식).",
            "반려동물 사료 등록(`CM-09`)·건강기능식품 표시(`CM-10`) 누락 상품의 일반 소비자 판매 통과 금지.",
            "부가가치세 포함/별도·포장 단위·로스율을 혼합한 비정규화 단가 비교 금지.",
        ),
    ),
    "A17": ActorProfileMeta(
        actor_id="A17",
        slug="a17-linked-venue-partner",
        cluster_code="A15~A17",
        jwt_role="partner",
        workspace_path="/partner",
        http_contract_note="`Bearer JWT(partner)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack`",
        prohibited_boundaries=(
            "비교 벤치마크 전용(`BenchmarkOnly`) 외부 장소를 실제 예약·정산 번들로 편입 금지 (Alloy 6 증명).",
            "실외 날씨 의존 장소(`VN-02`/`VN-07`/`VN-08`)를 실내 우천 대체 장소나 자동 환불 조건 없이 번들 확정 금지.",
            "타 파트너·사내 재무/인사/감사 API 경로 호출 차단 (`HTTP 403 insufficient_role`).",
        ),
    ),
}


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _sort_actor_key(actor_id: str) -> tuple[int, str]:
    digits = "".join(ch for ch in actor_id if ch.isdigit())
    return (int(digits) if digits else 999, actor_id)


def _collect_cluster_slices(slice_catalog: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    clusters_by_code: dict[str, dict[str, Any]] = {}
    for cluster in slice_catalog.get("actors") or []:
        if isinstance(cluster, dict) and cluster.get("code"):
            clusters_by_code[str(cluster["code"])] = cluster
    slices_by_id: dict[str, dict[str, Any]] = {}
    for item in slice_catalog.get("slices") or []:
        if isinstance(item, dict) and item.get("id"):
            slices_by_id[str(item["id"])] = item
    return clusters_by_code, slices_by_id


def _merge_raw_actors(biz_catalog: dict[str, Any], ops_catalog: dict[str, Any]) -> list[dict[str, Any]]:
    merged: list[dict[str, Any]] = []
    for scope, catalog in (("business", biz_catalog), ("operations", ops_catalog)):
        use_cases = [uc for uc in (catalog.get("use_cases") or []) if isinstance(uc, dict)]
        for actor in catalog.get("actors") or []:
            if not isinstance(actor, dict) or not actor.get("id"):
                continue
            actor_id = str(actor["id"])
            owned = [uc for uc in use_cases if str(uc.get("actor_id", "")) == actor_id]
            merged.append(
                {
                    "id": actor_id,
                    "scope": scope,
                    "group_id": str(actor.get("group_id", "")),
                    "group_label": str(actor.get("group_label", "")),
                    "label": str(actor.get("label", "")),
                    "role_summary": str(actor.get("role_summary", "")),
                    "use_cases": owned,
                }
            )
    merged.sort(key=lambda item: _sort_actor_key(str(item["id"])))
    return merged


def build_actor_records(repository_root: Path) -> list[dict[str, Any]]:
    """Assemble deterministic enriched actor records for all 17 actors from SSOT catalogs."""
    biz_catalog = _load_json(repository_root / BIZ_CATALOG_REL)
    ops_catalog = _load_json(repository_root / OPS_CATALOG_REL)
    slice_catalog = _load_json(repository_root / SLICE_CATALOG_REL)
    clusters_by_code, slices_by_id = _collect_cluster_slices(slice_catalog)
    raw_actors = _merge_raw_actors(biz_catalog, ops_catalog)

    records: list[dict[str, Any]] = []
    for actor in raw_actors:
        actor_id = str(actor["id"])
        profile = ACTOR_PROFILES.get(actor_id)
        if profile is None:
            raise ValueError(f"Actor '{actor_id}' is missing from ACTOR_PROFILES in scripts/sync_actor_docs.py")
        cluster = clusters_by_code.get(profile.cluster_code, {})
        slice_ids = [str(sid) for sid in (cluster.get("slices") or [])]
        linked_slices = [
            {
                "id": sid,
                "title": str(slices_by_id[sid].get("title", sid)),
                "filename": str(slices_by_id[sid].get("filename", "")),
            }
            for sid in slice_ids
            if sid in slices_by_id
        ]
        owned_ucs: list[dict[str, Any]] = actor["use_cases"]
        api_routes = sorted({str(route) for uc in owned_ucs for route in (uc.get("api_routes") or [])})
        workflows = sorted({str(wf) for uc in owned_ucs for wf in (uc.get("workflows") or [])})
        verify_commands = sorted({str(uc.get("verify_command", "")).strip() for uc in owned_ucs if uc.get("verify_command")})
        filename = f"{profile.slug}.md"
        records.append(
            {
                "id": actor_id,
                "scope": actor["scope"],
                "slug": profile.slug,
                "filename": filename,
                "path": f"{ACTORS_DIR_REL.as_posix()}/{filename}",
                "cluster_code": profile.cluster_code,
                "cluster_name": str(cluster.get("name", profile.cluster_code)),
                "cluster_token": str(cluster.get("token", "")),
                "group_label": actor["group_label"],
                "label": actor["label"],
                "role_summary": actor["role_summary"],
                "jwt_role": profile.jwt_role,
                "workspace_path": profile.workspace_path,
                "auth_boundary": str(cluster.get("auth_boundary", "")),
                "http_contract_note": profile.http_contract_note,
                "prohibited_boundaries": list(profile.prohibited_boundaries),
                "use_cases": owned_ucs,
                "use_case_ids": [str(uc.get("id", "")) for uc in owned_ucs],
                "api_routes": api_routes,
                "workflows": workflows,
                "slices": linked_slices,
                "verify_commands": verify_commands,
            }
        )
    return records


def _render_actor_use_cases_table(actor: dict[str, Any]) -> list[str]:
    lines = [
        "| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |",
        "| :---: | :--- | :--- | :--- |",
    ]
    for uc in actor["use_cases"]:
        uc_id = str(uc.get("id", ""))
        title = str(uc.get("title", "")).replace("|", "/")
        primary_module = str(uc.get("primary_module", ""))
        test_path = str(uc.get("test_path", ""))
        module_cell = f"[`{primary_module}`](../../../{primary_module})" if primary_module else "-"
        test_cell = f"[`{test_path}`](../../../{test_path})" if test_path else "-"
        lines.append(f"| `{uc_id}` | {title} | {module_cell} | {test_cell} |")
    return lines


def _render_actor_interfaces_section(actor: dict[str, Any]) -> list[str]:
    actor_id = actor["id"]
    if actor["api_routes"]:
        return [
            f"## 3. {actor_id} 호출 API 엔드포인트 ({len(actor['api_routes'])}건)",
            "",
            *[f"- `{route}`" for route in actor["api_routes"]],
            "",
        ]
    if actor["workflows"]:
        return [
            f"## 3. {actor_id} 관장 GitHub Actions 워크플로 ({len(actor['workflows'])}건)",
            "",
            *[f"- [`{workflow_path}`](../../../{workflow_path})" for workflow_path in actor["workflows"]],
            "",
        ]
    return [
        f"## 3. {actor_id} 실행 인터페이스",
        "",
        f"- CLI·검증 스크립트 기반 운영 경로 (`{actor['workspace_path']}`)",
        "",
    ]


def _render_actor_footer_nav(prev_actor: dict[str, Any] | None, next_actor: dict[str, Any] | None) -> str:
    nav_parts: list[str] = ["[전체 17대 액터 색인](README.md)"]
    if prev_actor is not None:
        nav_parts.append(f"이전 액터: [`{prev_actor['id']}` {prev_actor['label']}]({prev_actor['filename']})")
    if next_actor is not None:
        nav_parts.append(f"다음 액터: [`{next_actor['id']}` {next_actor['label']}]({next_actor['filename']})")
    return "- " + " · ".join(nav_parts)


def _render_single_actor_markdown(actor: dict[str, Any], prev_actor: dict[str, Any] | None, next_actor: dict[str, Any] | None) -> str:
    actor_id = actor["id"]
    label = actor["label"]
    uc_count = len(actor["use_cases"])
    route_count = len(actor["api_routes"])
    scope_ko = "비즈니스 액터" if actor["scope"] == "business" else "운영 · 플랫폼 액터"
    uc_range = ", ".join(actor["use_case_ids"])
    slice_links = " · ".join(
        f"[`{item['id']}`](../slices/{item['filename']})" for item in actor["slices"] if item.get("filename")
    )

    lines: list[str] = [
        "---",
        f"title: '{actor_id}. {label} 액터 핸드북'",
        f"description: '{actor_id}({label})의 JWT RBAC 역할({actor['jwt_role']}), 진입 워크스페이스({actor['workspace_path']}), 담당 유즈케이스 {uc_count}건, 호출 API {route_count}건 및 Fail-Closed 금지 경계'",
        "authors: [coralstay, ai-antigravity]",
        "license: MIT",
        "status: draft",
        f"created_date: '{DOC_DATE}'",
        f"updated_date: '{DOC_DATE}'",
        "---",
        "",
        f"# {actor_id}. {label}",
        "",
        f"<!-- [왜] {actor_id}({label})가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 {uc_count}건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->",
        f"<!-- [동작] {actor_id}의 역할 메타데이터, 유즈케이스({uc_range}), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->",
        "<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->",
        f"<!-- [한계] 본 문서는 {actor_id} 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->",
        "",
        f"> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: {slice_links or '[`slices/README.md`](../slices/README.md)'}",
        "",
        "## 1. 역할 개요 · 인증 경계 · 워크스페이스",
        "",
        "| 항목 | 확정 기준 |",
        "| :--- | :--- |",
        f"| **액터 식별자 · 분류** | `{actor_id}` · {scope_ko} · 클러스터 `{actor['cluster_code']}` (`{actor['cluster_token']}`) |",
        f"| **핵심 책임** | {actor['role_summary']} |",
        f"| **진입 워크스페이스** | `{actor['workspace_path']}` |",
        f"| **JWT RBAC 역할 (`ADR-0003 D34`)** | `{actor['jwt_role']}` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |",
        f"| **HTTP · 헤더 계약** | {actor['http_contract_note']} |",
        f"| **담당 규모** | 유즈케이스 `{uc_count}`건 (`{uc_range}`) · 직접 연결 API `{route_count}`건 |",
        "",
        f"## 2. {actor_id} 담당 유즈케이스 ({uc_count}건)",
        "",
        *_render_actor_use_cases_table(actor),
        "",
        *_render_actor_interfaces_section(actor),
        f"## 4. {actor_id} 연결 수직 슬라이스 및 검증 명령",
        "",
        *[f"- [`{slice_item['id']}` · {slice_item['title']}](../slices/{slice_item['filename']})" for slice_item in actor["slices"]],
    ]
    if actor["verify_commands"]:
        lines.extend(["", "```bash", *actor["verify_commands"][:3], "```"])
    lines.extend(
        [
            "",
            f"## 5. {actor_id} Fail-Closed 금지 경계",
            "",
            *[f"- {rule}" for rule in actor["prohibited_boundaries"]],
            "",
            _render_actor_footer_nav(prev_actor, next_actor),
        ]
    )
    return "\n".join(lines) + "\n"


def _render_actors_index_markdown(records: Sequence[dict[str, Any]]) -> str:
    total_ucs = sum(len(actor["use_cases"]) for actor in records)
    lines: list[str] = [
        "---",
        "title: basisbook 17대 액터별 핸드북 허브 (A01~A17)",
        "description: '15대 비즈니스 액터(A01~A12·A15~A17)와 2대 운영 액터(A13~A14)의 역할·JWT RBAC·워크스페이스·유즈케이스 77건·API·금지 경계 개별 문서 색인'",
        "authors: [coralstay, ai-antigravity]",
        "license: MIT",
        "status: draft",
        f"created_date: '{DOC_DATE}'",
        f"updated_date: '{DOC_DATE}'",
        "---",
        "",
        "# 17대 액터별 핸드북 허브 (`docs/specs/actors/`)",
        "",
        "<!-- [왜] 69개 비즈니스 유즈케이스와 8개 운영 유즈케이스가 얽힌 복잡한 도메인을 역할(액터) 단위로 쪼개 각 담당자가 자기 워크스페이스·API·금지 경계만 3분 안에 파악할 수 있게 한다. -->",
        "<!-- [동작] scripts/sync_actor_docs.py가 docs/use-cases/catalog.json, docs/runbooks/ops-use-cases.json, docs/specs/slices/catalog.json에서 17개 개별 핸드북과 본 색인을 자동 생성한다. -->",
        "<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 make verify-gates-and-tests. -->",
        "<!-- [한계] 본 디렉터리의 모든 마크다운은 자동 생성 산출물이므로 수동 편집 대신 원본 카탈로그와 scripts/sync_actor_docs.py를 수정한 뒤 재생성한다. -->",
        "",
        f"> 상위 색인: [`docs/specs/README.md`](../README.md) · 수직 슬라이스 허브: [`docs/specs/slices/README.md`](../slices/README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 전체 `{len(records)}`개 액터 · `{total_ucs}`건 유즈케이스(`69` 비즈니스 + `8` 운영)",
        "",
        "## 1. 17대 액터별 전용 핸드북 목록 (`A01`~`A17`)",
        "",
        "| 액터 | 클러스터 | 역할명 (핸드북 바로가기) | JWT RBAC | 워크스페이스 | 유즈케이스 | API |",
        "| :---: | :---: | :--- | :---: | :---: | :---: | :---: |",
    ]
    for actor in records:
        lines.append(
            f"| `{actor['id']}` | `{actor['cluster_code']}` | "
            f"[{actor['label']}]({actor['filename']}) | "
            f"`{actor['jwt_role']}` | `{actor['workspace_path']}` | "
            f"`{len(actor['use_cases'])}`건 | `{len(actor['api_routes'])}`건 |"
        )
    lines.extend(
        [
            "",
            "## 2. 동기화 및 검증 명령",
            "",
            "```bash",
            "PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_actor_docs.py --sync",
            "PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_actor_docs.py --check --json",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def render_actor_files(repository_root: Path) -> tuple[list[dict[str, Any]], dict[Path, str]]:
    """Build all 17 actor records and map every generated Markdown path to its canonical text."""
    records = build_actor_records(repository_root)
    actors_dir = repository_root / ACTORS_DIR_REL
    rendered: dict[Path, str] = {actors_dir / "README.md": _render_actors_index_markdown(records)}
    for idx, actor in enumerate(records):
        prev_actor = records[idx - 1] if idx > 0 else None
        next_actor = records[idx + 1] if idx + 1 < len(records) else None
        rendered[actors_dir / actor["filename"]] = _render_single_actor_markdown(actor, prev_actor, next_actor)
    return records, rendered


def sync_actor_docs(repository_root: Path) -> dict[str, Any]:
    """Write all 18 generated actor handbook Markdown files and remove stale orphan Markdown files."""
    records, rendered = render_actor_files(repository_root)
    actors_dir = repository_root / ACTORS_DIR_REL
    actors_dir.mkdir(parents=True, exist_ok=True)
    written_count = 0
    for target_path, content in rendered.items():
        if not target_path.is_file() or target_path.read_text(encoding="utf-8") != content:
            target_path.write_text(content, encoding="utf-8")
            written_count += 1
    for existing_md in sorted(actors_dir.glob("*.md")):
        if existing_md not in rendered:
            existing_md.unlink()
    return {
        "verdict": "PASS",
        "actors": len(records),
        "files_total": len(rendered),
        "files_written": written_count,
        "findings": [],
    }


def verify_actor_docs(repository_root: Path) -> dict[str, Any]:
    """Verify 1:1 parity and zero orphan files under docs/specs/actors/."""
    records, rendered = render_actor_files(repository_root)
    actors_dir = repository_root / ACTORS_DIR_REL
    findings: list[dict[str, str]] = []
    if not actors_dir.is_dir():
        findings.append({"code": "MISSING_ACTORS_DIR", "path": ACTORS_DIR_REL.as_posix(), "detail": "Directory missing"})
    else:
        for target_path, expected_content in sorted(rendered.items()):
            rel_path = target_path.relative_to(repository_root).as_posix()
            if not target_path.is_file():
                findings.append({"code": "MISSING_ACTOR_DOC", "path": rel_path, "detail": "Generated handbook missing"})
            elif target_path.read_text(encoding="utf-8") != expected_content:
                findings.append({"code": "ACTOR_DOC_DRIFT", "path": rel_path, "detail": "Handbook drifted from SSOT"})
        for existing_md in sorted(actors_dir.glob("*.md")):
            if existing_md not in rendered:
                rel_path = existing_md.relative_to(repository_root).as_posix()
                findings.append({"code": "ORPHAN_ACTOR_DOC", "path": rel_path, "detail": "Undeclared file in actors/"})
    return {
        "verdict": "PASS" if not findings else "FAIL",
        "actors": len(records),
        "files_total": len(rendered),
        "findings_count": len(findings),
        "findings": findings,
    }


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for synchronizing or checking per-actor handbooks."""
    parser = argparse.ArgumentParser(description="Generate or verify basisbook 17 per-actor handbooks.")
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--sync", action="store_true", help="Regenerate docs/specs/actors/ from SSOT catalogs")
    mode_group.add_argument("--check", action="store_true", help="Verify zero drift and zero orphan files")
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parsed_args = parser.parse_args(argv)

    repo_root = parsed_args.repo_root.resolve()
    result = sync_actor_docs(repo_root) if parsed_args.sync else verify_actor_docs(repo_root)
    if parsed_args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"[{result['verdict']}] sync_actor_docs: actors={result['actors']}, "
            f"files={result['files_total']}, findings={len(result['findings'])}"
        )
        for item in result["findings"]:
            print(f"  - {item['code']} [{item['path']}]: {item['detail']}", file=sys.stderr)
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
