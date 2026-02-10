from __future__ import annotations

from typing import Any, Dict, List

from .utils import make_id, now_iso


STAGE_SPECS = [
    ("learner", "创建学习者"),
    ("plan", "生成学习计划"),
    ("backlog", "生成 Sprint Backlog"),
    ("daily", "生成 Daily Plan"),
    ("tutor", "学科导师学习"),
    ("mentor", "科研导师学习"),
    ("evaluation", "提交评估"),
    ("dashboard", "仪表盘复盘"),
]


def _build_stage(stage_id: str, title: str, status: str) -> Dict[str, str]:
    return {
        "id": stage_id,
        "title": title,
        "status": status,
        "updated_at": now_iso(),
    }


def compute_progress(stages: List[Dict[str, str]]) -> Dict[str, Any]:
    total = len(stages)
    completed = len([row for row in stages if row.get("status") == "done"])
    rate = 0.0
    if total > 0:
        rate = round(completed / total, 4)
    return {"completed": completed, "total": total, "rate": rate}


def init_flow_state(
    learner_id: str,
    project_name: str,
    *,
    plan_id: str,
    backlog_id: str,
    daily_plan_id: str,
) -> Dict[str, Any]:
    stages: List[Dict[str, str]] = []
    for stage_id, title in STAGE_SPECS:
        status = "done" if stage_id in {"learner", "plan", "backlog", "daily"} else "todo"
        stages.append(_build_stage(stage_id, title, status))
    payload: Dict[str, Any] = {
        "flow_id": make_id("flow"),
        "learner_id": learner_id,
        "project_name": project_name,
        "plan_id": plan_id,
        "backlog_id": backlog_id,
        "daily_plan_id": daily_plan_id,
        "stages": stages,
        "progress": compute_progress(stages),
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }
    payload["next_stage"] = next_todo_stage(payload)
    return payload


def mark_stage_done(flow_state: Dict[str, Any], stage_id: str) -> Dict[str, Any]:
    stages = list(flow_state.get("stages", []))
    changed = False
    for stage in stages:
        if stage.get("id") == stage_id and stage.get("status") != "done":
            stage["status"] = "done"
            stage["updated_at"] = now_iso()
            changed = True
    if changed:
        flow_state["stages"] = stages
        flow_state["progress"] = compute_progress(stages)
        flow_state["updated_at"] = now_iso()
        flow_state["next_stage"] = next_todo_stage(flow_state)
    return flow_state


def next_todo_stage(flow_state: Dict[str, Any]) -> str | None:
    for stage in flow_state.get("stages", []):
        if stage.get("status") == "todo":
            return str(stage.get("id"))
    return None
