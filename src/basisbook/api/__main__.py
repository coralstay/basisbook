# ---
# title: basisbook.api.__main__
# description: 'Docker 컨테이너 및 Cloud Run v2에서 셸 래퍼 없이 uvicorn ASGI 서버를 기동하는 모듈 진입점'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] Dockerfile ENTRYPOINT에서 sh -c 셸 주입 경로를 제거하고 Cloud Run이 주입하는 PORT 환경변수로
#   uvicorn을 직접 기동하기 위한 실행 진입점을 제공한다.
# [동작] 입력: 환경변수 BASISBOOK_HOST(로컬 기본 127.0.0.1, Cloud Run 0.0.0.0) · PORT(로컬 기본 8000) ->
#   처리: uvicorn.run(basisbook.api.app:app) 호출 -> 출력: HTTP 서버 기동.
# [확인] docker run --rm -p 8080:8080 basisbook-api:local 및 /health 프로브.
# [한계] 워커 프로세스 수평 확장은 Cloud Run 인스턴스 오토스케일링에 위임한다.

"""Container entrypoint running uvicorn without an intermediate shell wrapper."""

from __future__ import annotations

import os

import uvicorn


def main() -> None:
    """Start uvicorn bound to 127.0.0.1:8000 locally or 0.0.0.0:$PORT in container/Cloud Run."""
    default_host = "0.0.0.0" if os.environ.get("K_SERVICE") else "127.0.0.1"
    host = os.environ.get("BASISBOOK_HOST", default_host).strip() or default_host
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run(
        "basisbook.api.app:app",
        host=host,
        port=port,
        log_level="info",
        proxy_headers=host == "0.0.0.0",
        forwarded_allow_ips="*" if host == "0.0.0.0" else "127.0.0.1",
    )


if __name__ == "__main__":
    main()
