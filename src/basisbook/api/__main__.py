# ---
# title: basisbook.api.__main__
# description: 'Docker 컨테이너 및 Cloud Run v2에서 셸 래퍼 없이 uvicorn ASGI 서버를 기동하는 모듈 진입점'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] Dockerfile ENTRYPOINT에서 sh -c 셸 주입 경로를 제거하고 Cloud Run이 주입하는 PORT 환경변수로
#   uvicorn을 직접 기동하기 위한 실행 진입점을 제공한다.
# [동작] 입력: 환경변수 PORT(기본 8080) -> 처리: uvicorn.run(basisbook.api.app:app) 호출 -> 출력: HTTP 서버 기동.
# [확인] docker run --rm -p 8080:8080 basisbook-api:local 및 /health 프로브.
# [한계] 워커 프로세스 수평 확장은 Cloud Run 인스턴스 오토스케일링에 위임한다.

"""Container entrypoint running uvicorn without an intermediate shell wrapper."""

from __future__ import annotations

import os

import uvicorn


def main() -> None:
    """Start uvicorn bound to 0.0.0.0:$PORT."""
    port = int(os.environ.get("PORT", "8080"))
    uvicorn.run(
        "basisbook.api.app:app",
        host="0.0.0.0",
        port=port,
        log_level="info",
        proxy_headers=True,
        forwarded_allow_ips="*",
    )


if __name__ == "__main__":
    main()
