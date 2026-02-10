from __future__ import annotations

import fcntl
import json
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional


class JSONStorage:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, name: str) -> Path:
        return self.base_dir / f"{name}.json"

    def _read(self, name: str) -> Dict[str, Any]:
        path = self._path(name)
        if not path.exists():
            return {}
        with path.open("r", encoding="utf-8") as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_SH)
            try:
                raw = f.read().strip()
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        if not raw:
            return {}
        return json.loads(raw)

    def _write(self, name: str, payload: Dict[str, Any]) -> None:
        path = self._path(name)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def _update(self, name: str, updater: Callable[[Dict[str, Any]], Dict[str, Any] | None]) -> Dict[str, Any]:
        path = self._path(name)
        if not path.exists():
            path.write_text("{}", encoding="utf-8")

        with path.open("r+", encoding="utf-8") as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            try:
                raw = f.read().strip()
                data: Dict[str, Any] = json.loads(raw) if raw else {}
                maybe = updater(data)
                if maybe is not None:
                    data = maybe
                f.seek(0)
                f.truncate()
                f.write(json.dumps(data, ensure_ascii=False, indent=2))
                f.flush()
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        return data

    def save_learner(self, learner: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            data[str(learner["learner_id"])] = learner

        self._update("learners", updater)

    def get_learner(self, learner_id: str) -> Optional[Dict[str, Any]]:
        data = self._read("learners")
        return data.get(learner_id)

    def save_plan(self, learner_id: str, plan: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            plans = data.get(learner_id, [])
            plans.append(plan)
            data[learner_id] = plans

        self._update("plans", updater)

    def latest_plan(self, learner_id: str) -> Optional[Dict[str, Any]]:
        data = self._read("plans")
        plans = data.get(learner_id, [])
        if not plans:
            return None
        return plans[-1]

    def list_plans(self, learner_id: str) -> List[Dict[str, Any]]:
        data = self._read("plans")
        return data.get(learner_id, [])

    def append_session(self, learner_id: str, record: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            rows = data.get(learner_id, [])
            rows.append(record)
            data[learner_id] = rows

        self._update("sessions", updater)

    def list_sessions(self, learner_id: str) -> List[Dict[str, Any]]:
        data = self._read("sessions")
        return data.get(learner_id, [])

    def append_mentor(self, learner_id: str, record: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            rows = data.get(learner_id, [])
            rows.append(record)
            data[learner_id] = rows

        self._update("mentor_sessions", updater)

    def list_mentor_sessions(self, learner_id: str) -> List[Dict[str, Any]]:
        data = self._read("mentor_sessions")
        return data.get(learner_id, [])

    def append_evaluation(self, learner_id: str, record: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            rows = data.get(learner_id, [])
            rows.append(record)
            data[learner_id] = rows

        self._update("evaluations", updater)

    def list_evaluations(self, learner_id: str) -> List[Dict[str, Any]]:
        data = self._read("evaluations")
        return data.get(learner_id, [])

    def save_review(self, release_id: str, decision: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            data[release_id] = decision

        self._update("reviews", updater)

    def save_build_run(self, run_id: str, payload: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            data[run_id] = payload

        self._update("build_runs", updater)

    def get_build_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        data = self._read("build_runs")
        return data.get(run_id)

    def save_backlog(self, backlog_id: str, payload: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            data[backlog_id] = payload

        self._update("backlogs", updater)

    def get_backlog(self, backlog_id: str) -> Optional[Dict[str, Any]]:
        data = self._read("backlogs")
        return data.get(backlog_id)

    def update_backlog_item_status(self, backlog_id: str, item_id: str, status: str) -> Dict[str, Any]:
        result: Dict[str, Any] = {}

        def updater(data: Dict[str, Any]) -> None:
            nonlocal result
            backlog = data.get(backlog_id)
            if backlog is None:
                raise ValueError(f"backlog not found: {backlog_id}")

            found = False
            for item in backlog.get("items", []):
                if str(item.get("item_id")) == item_id:
                    item["status"] = status
                    found = True
                    break
            if not found:
                raise ValueError(f"backlog item not found: {item_id}")

            data[backlog_id] = backlog
            result = backlog

        self._update("backlogs", updater)
        return result

    def save_daily_plan(self, plan_id: str, payload: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            data[plan_id] = payload

        self._update("daily_plans", updater)

    def get_daily_plan(self, plan_id: str) -> Optional[Dict[str, Any]]:
        data = self._read("daily_plans")
        return data.get(plan_id)

    def append_event(self, event: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            rows = data.get("rows", [])
            rows.append(event)
            data["rows"] = rows

        self._update("events", updater)

    def save_flow_state(self, learner_id: str, payload: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            data[learner_id] = payload

        self._update("flow_states", updater)

    def get_flow_state(self, learner_id: str) -> Optional[Dict[str, Any]]:
        data = self._read("flow_states")
        return data.get(learner_id)

    def list_events(self, *, learner_id: str | None = None, limit: int = 30) -> List[Dict[str, Any]]:
        data = self._read("events")
        rows = list(data.get("rows", []))
        if learner_id is not None:
            rows = [row for row in rows if str(row.get("learner_id", "")) == learner_id]
        if limit > 0:
            rows = rows[-limit:]
        return rows

    def save_user(self, user: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            data[str(user["user_id"])] = user

        self._update("users", updater)

    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        data = self._read("users")
        return data.get(user_id)

    def find_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        target = email.strip().lower()
        data = self._read("users")
        for user in data.values():
            if str(user.get("email", "")).lower() == target:
                return user
        return None

    def save_auth_session(self, token: str, payload: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            data[token] = payload

        self._update("auth_sessions", updater)

    def get_auth_session(self, token: str) -> Optional[Dict[str, Any]]:
        data = self._read("auth_sessions")
        return data.get(token)

    def save_subscription(self, user_id: str, payload: Dict[str, Any]) -> None:
        def updater(data: Dict[str, Any]) -> None:
            rows = data.get(user_id, [])
            rows.append(payload)
            data[user_id] = rows

        self._update("subscriptions", updater)

    def latest_subscription(self, user_id: str) -> Optional[Dict[str, Any]]:
        data = self._read("subscriptions")
        rows = data.get(user_id, [])
        if not rows:
            return None
        return rows[-1]

    def list_subscriptions(self, user_id: str) -> List[Dict[str, Any]]:
        data = self._read("subscriptions")
        return data.get(user_id, [])

    def update_subscription(self, user_id: str, order_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        result: Dict[str, Any] = {}

        def updater(data: Dict[str, Any]) -> None:
            nonlocal result
            rows = data.get(user_id, [])
            found = False
            for idx, row in enumerate(rows):
                if str(row.get("order_id")) == order_id:
                    rows[idx] = payload
                    found = True
                    break
            if not found:
                raise ValueError(f"subscription order not found: {order_id}")
            data[user_id] = rows
            result = payload

        self._update("subscriptions", updater)
        return result
