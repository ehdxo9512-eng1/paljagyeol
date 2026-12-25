#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""로컬 사본 전용 서버 (2026-12-26 · 라이브 무변경).

기존 checkout-server 사본(checkout/) 위에 새 모듈 두 개를 붙여 띄운다.
  · checkout.kakao_auth   — /api/auth/kakao/login · /api/auth/kakao/callback · /api/auth/me · /api/auth/logout (+unlink, mock)
  · checkout.library_api  — /api/library · /api/library/claim · /api/library/free · /api/library/<id> · hide
  · frontend/             — /staging/index_v15_kakao_staging.html · /staging/<asset>

실행(로컬 전용):
  KAKAO_MOCK=1 KAKAO_LOGIN_ENABLED=1 SESSION_SECRET=dev-local \
  CHECKOUT_DATA_DIR=/tmp/pj-staging-data PORT=8799 \
  python3 staging_server.py

※ 이 파일은 라이브 서버(/opt/paljagyeol)에 배포하지 않는다.
   라이브 배포는 README.md 의 체크리스트(배포 전 확인)를 따른다.
"""
from __future__ import annotations

import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from flask import send_file, send_from_directory  # noqa: E402

from checkout import app as appmod  # noqa: E402
from checkout import db, kakao_auth, kakao_schema, library_api  # noqa: E402

FRONTEND_DIR = (HERE.parent / "frontend").resolve()
STAGING_INDEX = "index_v15_kakao_staging.html"


def create_staging_app():
    """기존 create_app() 그대로 + 카카오/보관함 블루프린트 + /staging 정적."""
    app = appmod.create_app()
    kakao_schema.ensure_kakao_schema_at(db.db_path())
    app.register_blueprint(kakao_auth.bp)
    app.register_blueprint(library_api.bp)

    @app.get("/staging/")
    @app.get("/staging/index_v15_kakao_staging.html")
    def staging_index():
        resp = send_file(str(FRONTEND_DIR / STAGING_INDEX), mimetype="text/html", max_age=0)
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["X-Robots-Tag"] = "noindex, nofollow"
        return resp

    @app.get("/staging/<path:filename>")
    def staging_asset(filename):
        return send_from_directory(str(FRONTEND_DIR), filename, max_age=0)

    return app


if __name__ == "__main__":
    application = create_staging_app()
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8799"))
    print("staging_server: http://%s:%d/staging/index_v15_kakao_staging.html  (KAKAO_MOCK=%s · data=%s)"
          % (host, port, kakao_auth.is_mock(), db.db_path()), flush=True)
    application.run(host=host, port=port, threaded=True, debug=False, use_reloader=False)
