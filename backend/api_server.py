#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import mimetypes
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Dict, Tuple
from urllib.parse import urlparse

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from aiedu.engine import AIEducationEngine


def _json_response(handler: BaseHTTPRequestHandler, status: int, payload: Dict[str, Any]) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def _parse_json_body(handler: BaseHTTPRequestHandler) -> Dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0"))
    if length <= 0:
        return {}
    raw = handler.rfile.read(length).decode("utf-8")
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid json body: {exc}") from exc


def _safe_static_file(static_dir: Path, req_path: str) -> Path:
    clean = req_path.lstrip("/")
    if clean == "":
        clean = "index.html"
    candidate = (static_dir / clean).resolve()
    static_root = static_dir.resolve()
    if not str(candidate).startswith(str(static_root)):
        raise FileNotFoundError("unsafe path")
    return candidate


def handle_api_request(
    engine: AIEducationEngine,
    method: str,
    path: str,
    body: Dict[str, Any],
) -> Tuple[int, Dict[str, Any]] | None:
    if method == "GET" and path == "/api/v1/health":
        return HTTPStatus.OK, {"status": "ok"}

    if method == "GET" and path.startswith("/api/v1/dashboard/"):
        learner_id = path.replace("/api/v1/dashboard/", "", 1).strip()
        if not learner_id:
            return HTTPStatus.BAD_REQUEST, {"error": "ValidationError", "message": "learner_id is required"}
        payload = engine.learner_dashboard(learner_id)
        return HTTPStatus.OK, payload

    if method == "GET" and path.startswith("/api/v1/auth/profile/"):
        user_id = path.replace("/api/v1/auth/profile/", "", 1).strip()
        if not user_id:
            return HTTPStatus.BAD_REQUEST, {"error": "ValidationError", "message": "user_id is required"}
        payload = engine.get_user_profile(user_id)
        return HTTPStatus.OK, payload

    if method == "GET" and path.startswith("/api/v1/records/"):
        learner_id = path.replace("/api/v1/records/", "", 1).strip()
        if not learner_id:
            return HTTPStatus.BAD_REQUEST, {"error": "ValidationError", "message": "learner_id is required"}
        payload = engine.get_learning_records(learner_id)
        return HTTPStatus.OK, payload

    if method == "GET" and path == "/api/v1/subscription/plans":
        payload = engine.list_subscription_plans()
        return HTTPStatus.OK, payload

    if method == "GET" and path.startswith("/api/v1/system/build-run/"):
        run_id = path.replace("/api/v1/system/build-run/", "", 1).strip()
        if not run_id:
            return HTTPStatus.BAD_REQUEST, {"error": "ValidationError", "message": "run_id is required"}
        payload = engine.get_team_build_run(run_id)
        return HTTPStatus.OK, payload

    if method == "GET" and path.startswith("/api/v1/system/backlog/"):
        backlog_id = path.replace("/api/v1/system/backlog/", "", 1).strip()
        if not backlog_id:
            return HTTPStatus.BAD_REQUEST, {"error": "ValidationError", "message": "backlog_id is required"}
        payload = engine.get_sprint_backlog(backlog_id)
        return HTTPStatus.OK, payload

    if method == "GET" and path.startswith("/api/v1/system/daily-plan/"):
        plan_id = path.replace("/api/v1/system/daily-plan/", "", 1).strip()
        if not plan_id:
            return HTTPStatus.BAD_REQUEST, {"error": "ValidationError", "message": "plan_id is required"}
        payload = engine.get_daily_plan(plan_id)
        return HTTPStatus.OK, payload

    if method == "GET" and path.startswith("/api/v1/product-flow/"):
        subpath = path.replace("/api/v1/product-flow/", "", 1).strip("/")
        if not subpath:
            return HTTPStatus.BAD_REQUEST, {"error": "ValidationError", "message": "learner_id is required"}
        parts = subpath.split("/")
        learner_id = parts[0]
        if len(parts) == 1:
            payload = engine.get_main_product_flow(learner_id)
            return HTTPStatus.OK, payload
        if len(parts) == 2 and parts[1] == "overview":
            payload = engine.get_product_flow_overview(learner_id)
            return HTTPStatus.OK, payload
        if len(parts) == 2 and parts[1] == "events":
            payload = engine.get_product_flow_events(learner_id, limit=30)
            return HTTPStatus.OK, payload
        return HTTPStatus.NOT_FOUND, {"error": "NotFound", "message": "product flow endpoint not found"}

    if method == "POST" and path == "/api/v1/learners":
        payload = engine.create_learner(
            name=str(body.get("name", "")).strip() or "Learner",
            target=str(body.get("target", "")).strip() or "通用学习目标",
            weekly_hours=float(body.get("weekly_hours", 10)),
            exam_track=bool(body.get("exam_track", True)),
            project_track=bool(body.get("project_track", True)),
        )
        return HTTPStatus.CREATED, payload

    if method == "POST" and path == "/api/v1/auth/register":
        payload = engine.register_user(
            name=str(body.get("name", "")).strip() or "User",
            email=str(body.get("email", "")).strip(),
            password=str(body.get("password", "")).strip(),
            target=str(body.get("target", "")).strip() or "通用学习目标",
            weekly_hours=float(body.get("weekly_hours", 8)),
        )
        return HTTPStatus.CREATED, payload

    if method == "POST" and path == "/api/v1/auth/login":
        payload = engine.login_user(
            email=str(body.get("email", "")).strip(),
            password=str(body.get("password", "")).strip(),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/auth/profile/update":
        payload = engine.update_user_profile(
            user_id=str(body.get("user_id", "")).strip(),
            name=body.get("name"),
            target=body.get("target"),
            weekly_hours=float(body["weekly_hours"]) if "weekly_hours" in body else None,
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/learning-plan/generate":
        learner_id = str(body.get("learner_id", "")).strip()
        payload = engine.generate_learning_plan(
            learner_id=learner_id,
            target=body.get("target"),
            weekly_hours=float(body["weekly_hours"]) if "weekly_hours" in body else None,
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/tutor/session":
        payload = engine.tutor_session(
            learner_id=str(body.get("learner_id", "")).strip(),
            subject=str(body.get("subject", "")).strip(),
            message=str(body.get("message", "")).strip(),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/research/mentor":
        payload = engine.mentor_session(
            learner_id=str(body.get("learner_id", "")).strip(),
            topic=str(body.get("topic", "")).strip(),
            stage=str(body.get("stage", "")).strip(),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/evaluation/submit":
        payload = engine.submit_evaluation(
            learner_id=str(body.get("learner_id", "")).strip(),
            score_events=list(body.get("scores", [])),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/review/gate-check":
        payload = engine.review_gate_check(
            release_id=str(body.get("release_id", "")).strip() or "release_unnamed",
            checks=list(body.get("checks", [])),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/system/build-run":
        payload = engine.create_team_build_run(
            project_name=str(body.get("project_name", "")).strip() or "AI Education System",
            objective=str(body.get("objective", "")).strip() or "构建 AI 原生教育系统",
            checks=dict(body.get("checks", {})),
            max_rounds=int(body.get("max_rounds", 2)),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/system/backlog/generate":
        payload = engine.create_sprint_backlog(
            project_name=str(body.get("project_name", "")).strip() or "AI Education System",
            sprint_count=int(body.get("sprint_count", 2)),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/system/backlog/item-status":
        payload = engine.update_backlog_item_status(
            backlog_id=str(body.get("backlog_id", "")).strip(),
            item_id=str(body.get("item_id", "")).strip(),
            status=str(body.get("status", "")).strip(),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/system/daily-plan/create":
        payload = engine.create_daily_plan(
            backlog_id=str(body.get("backlog_id", "")).strip(),
            day=body.get("day"),
            max_items=int(body.get("max_items", 5)),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/product-flow/start":
        payload = engine.start_main_product_flow(
            name=str(body.get("name", "")).strip() or "Learner",
            target=str(body.get("target", "")).strip() or "通用学习目标",
            weekly_hours=float(body.get("weekly_hours", 10)),
            project_name=str(body.get("project_name", "")).strip() or "AI 原生教育系统主流程",
            sprint_count=int(body.get("sprint_count", 2)),
            max_daily_items=int(body.get("max_daily_items", 5)),
            exam_track=bool(body.get("exam_track", True)),
            project_track=bool(body.get("project_track", True)),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/product-flow/advance":
        payload = engine.advance_main_product_flow(
            learner_id=str(body.get("learner_id", "")).strip(),
            subject=str(body.get("subject", "math")).strip() or "math",
            message=str(body.get("message", "我今天该先做哪些关键任务？")).strip(),
            topic=str(body.get("topic", "AI 教育系统效果评估")).strip(),
            research_stage=str(body.get("research_stage", "method")).strip(),
            scores=list(body.get("scores", [])) if "scores" in body else None,
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/product-flow/advance-auto":
        learner_id = str(body.get("learner_id", "")).strip()
        payload = engine.auto_advance_main_product_flow(learner_id)
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/subscription/checkout":
        payload = engine.create_subscription_checkout(
            user_id=str(body.get("user_id", "")).strip(),
            plan_code=str(body.get("plan_code", "")).strip(),
            billing_cycle=str(body.get("billing_cycle", "monthly")).strip(),
        )
        return HTTPStatus.OK, payload

    if method == "POST" and path == "/api/v1/subscription/activate":
        payload = engine.activate_subscription(
            user_id=str(body.get("user_id", "")).strip(),
            order_id=str(body.get("order_id", "")).strip(),
        )
        return HTTPStatus.OK, payload

    return None


def create_handler(engine: AIEducationEngine, static_dir: Path) -> Callable[..., BaseHTTPRequestHandler]:
    class APIHandler(BaseHTTPRequestHandler):
        server_version = "AIEduServer/0.1"

        def log_message(self, format: str, *args: object) -> None:  # noqa: A003
            return

        def _handle_exception(self, exc: Exception) -> None:
            _json_response(
                self,
                HTTPStatus.BAD_REQUEST,
                {"error": exc.__class__.__name__, "message": str(exc)},
            )

        def _serve_static(self, req_path: str) -> None:
            try:
                file_path = _safe_static_file(static_dir, req_path)
                if not file_path.exists() or not file_path.is_file():
                    raise FileNotFoundError(f"not found: {req_path}")
                content = file_path.read_bytes()
                content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            except Exception:
                _json_response(self, HTTPStatus.NOT_FOUND, {"error": "NotFound", "message": "static file not found"})

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = parsed.path
            try:
                result = handle_api_request(engine, "GET", path, {})
                if result is not None:
                    status, payload = result
                    _json_response(self, status, payload)
                    return
                self._serve_static(path)
            except Exception as exc:
                self._handle_exception(exc)

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = parsed.path
            try:
                body = _parse_json_body(self)
                result = handle_api_request(engine, "POST", path, body)
                if result is None:
                    _json_response(self, HTTPStatus.NOT_FOUND, {"error": "NotFound", "message": "endpoint not found"})
                    return
                status, payload = result
                _json_response(self, status, payload)
            except Exception as exc:
                self._handle_exception(exc)

    return APIHandler


def create_server(host: str, port: int, data_dir: Path, static_dir: Path) -> ThreadingHTTPServer:
    engine = AIEducationEngine(data_dir=data_dir)
    handler_cls = create_handler(engine, static_dir)
    return ThreadingHTTPServer((host, port), handler_cls)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI Education API Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--static-dir", default="frontend/app")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    server = create_server(
        host=args.host,
        port=args.port,
        data_dir=Path(args.data_dir),
        static_dir=Path(args.static_dir),
    )
    print(f"Serving on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
