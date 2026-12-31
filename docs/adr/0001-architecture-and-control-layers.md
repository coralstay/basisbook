---
title: ADR-0001 12계층 아키텍처 및 제어 경계 결정
description: 'basisbook의 12개 제어·도메인 계층, Temporal-LangGraph 책임 분리, 결정적 수치 계산 분리, Google AI Ultra 공식 크레딧 연동 결정 기록'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# ADR-0001: 12계층 아키텍처 · `Temporal`-`LangGraph` 경계 · 수치 비교 3단계 분리

<!-- [왜] 근거 추적형 문서 연구·수치 비교 봇의 핵심 기술 선택과 경계 조건을 Why·How·Verify·Limit 프레임워크로 영구 기록한다. -->
<!-- [동작] 12계층 기술 스택, Temporal과 LangGraph 분리 규칙, 수치 추출·계산·검증 3단계, Tier 1+ 선택 확장 경계와 ADR-0002 부분 대체 범위를 명문화한다. -->
<!-- [확인] src/basisbook/domain/ports/control_ports.py(14개 포트), tests/unit/test_domain_policies.py, make verify-gates-and-tests. -->
<!-- [한계] 본 문서의 gVisor 동적 재무코드 실행과 Google AI Studio 국외 직접 전송 전제는 ADR-0002(D05·D30·O1=A)로 공식 대체되었으며, 영속 DB·Temporal·LangGraph·메신저 채널은 Tier 1+ 선택 확장 계층으로 분리 보관한다. -->

> **부분 대체 안내 (`O1=A` 확정, 2027-01-01)**: 본 문서 중 **유효 유지 항목**은 `Functional Core, Imperative Shell (함수형 코어, 명령형 셸)`, 외부 의존성 `0`개 도메인 코어, `14`개 `Protocol` 포트 계약, `PDF` 제외 `7`종 파일 파싱 경계입니다. 반면 아래 두 항목은 [ADR-0002](0002-master-decisions-and-v3-architecture.md)로 공식 대체(`superseded`)되었고, `Temporal`·`LangGraph`·`PostgreSQL`/`MinIO`/`Redis`·메신저 3종은 `Tier 0` 무상태 코어와 분리된 **`Tier 1+` 선택 확장 계층**으로 격리합니다.
> 1. `gVisor` 동적 재무 코드 실행 -> **고정 결정론 파이썬 수식 전용** (`ADR-0002` `D05`)
> 2. `Google AI Studio` 해외 직접 전송 -> **`BASISBOOK_ALLOW_OVERSEAS_LLM=false` 기본 차단 및 국내 리전(`asia-northeast3`) 우선** (`ADR-0002` `D30`)

## 1. 왜 이 아키텍처가 필요한가 (Why · 문제와 배경)

일반 에이전트 프레임워크만 연결해 문서 수치 비교 봇을 만들면 네 가지 구조적 결함이 반복된다.

1. **표·단위 손실 및 변환 오차**: PDF·이진 오피스 문서 변환은 병합 셀·줄바꿈·문자 인식 오차를 만들고, 일반 텍스트 청킹은 표의 행·열 헤더와 단위 표기("(단위: 백만원)")를 숫자와 분리한다.
2. **모델 암산 환각**: `Large Language Model (대규모 언어 모델)`이 직접 합계·증감률·단위 환산을 계산하면 부동소수점·산술·근거 없는 숫자 생성 오류가 발생한다.
3. **장기 대기·장애 복구 취약**: 사람 개입 승인 대기나 다수 문서 분석 도중 프로세스가 재시작되면 상태가 유실되거나 외부 도구가 중복 실행된다.
4. **워커-게이트웨이 스트리밍 단절**: 백그라운드 워커와 웹·메신저 서버가 분리될 때 실시간 진행 이벤트와 재연결 재생 경로가 누락된다.

## 2. 어떻게 동작하는가 (How · 핵심 경계와 입출력)

### 2.1 `Functional Core, Imperative Shell (함수형 코어, 명령형 셸)`
- `src/basisbook/domain/`은 파이썬 표준 라이브러리만 사용한다(외부 의존성 `0`개).
- 모든 외부 인프라(`FastAPI`, `Redis Streams`, `MinIO`, `PostgreSQL`/`pgvector`, `PyYAML`, `markdown-it-py`, `Docker`/`gVisor`, `LiteLLM`, `LangGraph`, `Temporal`, `OpenTelemetry`/`Langfuse`)는 `src/basisbook/domain/ports/control_ports.py`의 14개 `Protocol` 포트 뒤로 격리한다.

### 2.2 `Temporal`과 `LangGraph` 책임 분리
- `Temporal` 워크플로우는 결정론을 유지하며 작업 수명 주기, 테넌트 동시성 큐, 장기 승인 시그널 대기, 취소 시그널, 전체 시간 상한만 담당한다.
- `LangGraph`는 `Temporal` 액티비티 내부에서 `PostgreSQL` 체크포인터와 함께 실행되고 노드마다 하트비트를 전송한다. 승인 중단점(`interrupt()`)에 도달하면 액티비티를 즉시 종료해 워커를 반납하고, 승인 시그널 수신 후 체크포인트에서 재개한다.

### 2.3 입력 형식 엄격 한정(PDF 전면 제외) 및 수치 추출·비교·검증 3단계 분리
- **허용 입력 형식 3개 군 7종 엄격 한정 (`input_format_policy.py`)**:
  - **정형 표 (`2종`)**: `CSV` (`.csv`), `TSV` (`.tsv`)
  - **반정형 (`3종 한정`)**: `JSON` (`.json`), `JSONL`/`NDJSON` (`.jsonl`, `.ndjson`), `YAML` (`.yaml`, `.yml`) — `XML`·`HTML`·`TOML`·`INI` 제외
  - **비정형 평문 (`2종 한정`)**: `Markdown` (`.md`), `Plain Text` (`.txt`)
  - **명시적 차단 (`Fail-Closed`)**: `PDF` (`.pdf`), 바이너리 오피스(`.xlsx`/`.xls`/`.docx`/`.hwp`), `XML`/`HTML`은 변환 오차와 표 깨짐을 막기 위해 앞단 도메인 정책에서 즉시 거부(`UnsupportedDocumentFormatError`)한다.
1. **구조화 추출**: 허용된 원본 파일을 `SHA-256`으로 `MinIO`에 불변 저장하고, 표준 `csv`/`json`·`PyYAML(safe_load)`·`markdown-it-py`로 행·줄·JSON Pointer 좌표를 보존해 `PostgreSQL` `numeric_facts` 원장에 `Decimal` 원형으로 기록한다.
2. **비교 가능성 검사 및 격리 계산**: `comparison_policy.py`가 단위·통화·기간·회계기준 일치를 검사하고, 통과한 수치만 `Docker`/`gVisor` 격리 샌드박스의 `Decimal`·`pint`·`pandas` 코드로 계산해 코드·결과 해시를 `calculation_records`에 보존한다.
3. **주장-근거 강제 검증**: `claim_verification_policy.py`가 보고서 초안의 모든 수치 주장을 `numeric_facts`와 `calculation_records`에 1:1 대조해 미근거·불일치 숫자를 차단한다.

### 2.4 Google AI Ultra 크레딧 활용 경계
- 소비자 웹 세션 스크래핑 대신 Google AI Ultra 구독의 월간 Google AI Studio / Google Cloud 크레딧을 공식 `Gemini` 인증 키에 연결해 `LiteLLM`으로 호출한다.
- 경량 Flash 모델(분류·추출), 상위 Pro 모델(계획·상충 해석·보고서 합성), 멀티모달 모델(차트 이미지 한정) 3계층 라우팅과 명시적 컨텍스트 캐싱, `ExecutionBudgetLimit` 회로 차단기를 적용한다.

## 3. 무엇으로 확인하는가 (Verify · 판정 기준)

- `tests/unit/test_domain_policies.py`: 단위·통화·기간·회계기준 불일치 차단, 잠정치 대 확정치 상충 탐지, 환각 수치 차단, 예산 초과 차단, 타 테넌트 승인 차단, 도메인 코어 외부 `import` `0`건 AST 검증.
- `make verify-gates-and-tests`: `source-header lint --strict .`, `ruff check`, `generate_tech_stack_docs.py --check`, `build_site.py --check --strict --json`, 전체 단위 테스트 통과.
- 2~4단계 추가 게이트: 실제 `PostgreSQL`·`Redis Streams`·`MinIO`·`Temporal`·`Docker` 샌드박스 통합·보안 테스트 및 `DeepEval` 골든셋.

## 4. 어디까지이고 대가·한계는 무엇인가 (Limit & Trade-off)

- **의도적 제외**: `PDF`·바이너리 오피스 문서 변환(표·숫자 추출 오차로 `Decimal 0원 오차` 훼손), `XML`·`HTML` 웹 스크래핑, 실시간 양방향 음성·영상 스트리밍은 범위 밖이다.
- **로컬 개발 경계**: macOS 로컬 개발 환경에서는 리눅스 커널 전용 `gVisor`(`runsc`) 대신 Docker 가상머신 경계와 `--network none`·읽기 전용 루트·비권한 사용자 제약으로 동작하며, `gVisor` 커널 격리는 리눅스 운영 호스트에서 검증한다.
- **인프라 복잡도 대가**: 자체 호스팅 일관성을 위해 `PostgreSQL`, `Redis`, `MinIO`, `Temporal`, `Langfuse` 컨테이너를 `Docker Compose`로 함께 운영한다.
