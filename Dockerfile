# ---
# title: Dockerfile
# description: 'Checkov·Trivy HIGH/CRITICAL 0-CVE 기준을 충족하는 비루트(UID 10001) 멀티스테이지 Python 3.14 Cloud Run 컨테이너'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] Python 3.14 FastAPI 서버를 1초 미만 콜드 스타트, 비루트 사용자(UID 10001), 최소 OS 표면적,
#   내장 HEALTHCHECK 및 Trivy CVE HIGH/CRITICAL 0건 상태로 Google Cloud Run v2에 배포한다.
# [동작] Stage 1(builder)에서 가상환경에 런타임 패키지만 빌드하고 Stage 2(runtime)에서 패치된 slim 베이스에
#   비루트 사용자와 가상환경만 복사해 python -m basisbook.api로 기동한다.
# [확인] docker build, trivy image --severity HIGH,CRITICAL --exit-code 1, checkov -d . --framework dockerfile.
# [한계] 1단계 런타임 의존성만 포함하며 2~4단계 LangGraph/Temporal 워커는 별도 워커 이미지로 분리한다.

FROM python:3.14-slim-bookworm AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY pyproject.toml README.md LICENSE ./
COPY src ./src

RUN pip install --upgrade "pip>=25.0" "setuptools>=78.1.1" "wheel>=0.45.1" \
    && pip install --no-cache-dir . \
    && pip uninstall -y pip setuptools wheel \
    && rm -rf /opt/venv/lib/python3.14/site-packages/pip* \
       /opt/venv/lib/python3.14/site-packages/setuptools* \
       /opt/venv/lib/python3.14/site-packages/wheel* \
       /opt/venv/lib/python3.14/site-packages/pkg_resources*


FROM python:3.14-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    BASISBOOK_HOST=0.0.0.0 \
    BASISBOOK_DB_PATH=/tmp/basisbook/basisbook.db \
    PORT=8080

RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
       /usr/local/lib/python3.14/ensurepip \
       /usr/local/lib/python3.14/site-packages/pip* \
       /usr/local/lib/python3.14/site-packages/setuptools* \
       /usr/local/lib/python3.14/site-packages/wheel* \
       /usr/local/lib/python3.14/site-packages/pkg_resources* \
       /usr/local/bin/pip* \
       /usr/local/bin/wheel* \
    && groupadd --gid 10001 basisbook \
    && useradd --uid 10001 --gid 10001 --home-dir /app --shell /usr/sbin/nologin --no-create-home basisbook

WORKDIR /app

COPY --from=builder --chown=10001:10001 /opt/venv /opt/venv
COPY --from=builder --chown=10001:10001 /build/src /app/src

USER 10001:10001

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\", \"8080\")}/health', timeout=3)"]

ENTRYPOINT ["python", "-m", "basisbook.api"]
