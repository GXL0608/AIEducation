from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from .utils import make_id, now_iso


def _load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _role_lookup(agents: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {role["id"]: role for role in agents.get("roles", [])}


def _collect_artifacts(workflow: Dict[str, Any], roles: Dict[str, Dict[str, Any]]) -> List[Dict[str, str]]:
    artifacts: List[Dict[str, str]] = []
    for phase in workflow.get("phases", []):
        for role_id in phase.get("roles", []):
            role = roles.get(role_id, {})
            for idx, out in enumerate(role.get("outputs", [])):
                artifacts.append(
                    {
                        "artifact_id": f"{role_id}_{idx+1}",
                        "phase_id": phase.get("id", ""),
                        "role_id": role_id,
                        "title": str(out),
                        "status": "draft",
                    }
                )
    return artifacts


def _evaluate_round(
    workflow: Dict[str, Any],
    artifacts: List[Dict[str, str]],
    checks: Dict[str, bool],
) -> Tuple[str, List[str]]:
    findings: List[str] = []
    titles = {row["title"] for row in artifacts}

    required_titles = {
        "PRD",
        "架构设计文档",
        "算法方案",
        "后端服务",
        "前端应用",
        "测试报告",
        "交付验收清单",
        "竞品分析报告",
    }
    for title in sorted(required_titles):
        if title not in titles:
            findings.append(f"缺失关键产物：{title}")

    required_checks = workflow.get("review_gate", {}).get("rules", [])
    if required_checks:
        if not checks.get("tests_passed", False):
            findings.append("测试门禁不通过")
        if not checks.get("p0_closed", False):
            findings.append("存在 P0 缺陷未关闭")
        if not checks.get("rollback_ready", False):
            findings.append("缺失回滚方案")
        if not checks.get("observability_ready", False):
            findings.append("可观测性未就绪")

    if findings:
        return "rejected", findings
    return "approved", []


def _build_phase_reports(workflow: Dict[str, Any], roles: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
    reports: List[Dict[str, Any]] = []
    for phase in workflow.get("phases", []):
        role_items: List[Dict[str, Any]] = []
        for role_id in phase.get("roles", []):
            role = roles[role_id]
            role_items.append(
                {
                    "role_id": role_id,
                    "role_title": role["title"],
                    "mission": role["mission"],
                    "actions": role.get("responsibilities", [])[:3],
                    "outputs": role.get("outputs", []),
                }
            )
        reports.append(
            {
                "phase_id": phase.get("id"),
                "phase_name": phase.get("name"),
                "phase_outputs": phase.get("outputs", []),
                "roles": role_items,
            }
        )
    return reports


def execute_team_build(
    *,
    project_name: str,
    objective: str,
    agents_path: Path,
    workflow_path: Path,
    checks: Dict[str, bool] | None = None,
    max_rounds: int = 2,
) -> Dict[str, Any]:
    agents = _load_json(agents_path)
    workflow = _load_json(workflow_path)
    roles = _role_lookup(agents)
    phase_reports = _build_phase_reports(workflow, roles)

    run_id = make_id("run")
    created_at = now_iso()
    checks_map = {
        "tests_passed": True,
        "p0_closed": True,
        "rollback_ready": True,
        "observability_ready": True,
    }
    if checks:
        checks_map.update({k: bool(v) for k, v in checks.items()})

    rounds: List[Dict[str, Any]] = []
    artifacts = _collect_artifacts(workflow, roles)
    decision = "rejected"
    findings: List[str] = []

    for round_no in range(1, max_rounds + 1):
        decision, findings = _evaluate_round(workflow, artifacts, checks_map)
        rounds.append(
            {
                "round": round_no,
                "decision": decision,
                "findings": findings,
                "artifact_count": len(artifacts),
                "checks": checks_map,
            }
        )

        if decision == "approved":
            break

        # High-pressure reviewer forces remediation; next round simulates fixes.
        checks_map = {key: True for key in checks_map}
        for row in artifacts:
            row["status"] = "revised"

    final_status = "approved" if decision == "approved" else "rejected"
    return {
        "run_id": run_id,
        "project_name": project_name,
        "objective": objective,
        "created_at": created_at,
        "phase_reports": phase_reports,
        "artifacts": artifacts,
        "rounds": rounds,
        "final_status": final_status,
    }


def generate_backlog(
    *,
    project_name: str,
    agents_path: Path,
    workflow_path: Path,
    sprint_count: int = 2,
) -> Dict[str, Any]:
    agents = _load_json(agents_path)
    workflow = _load_json(workflow_path)
    roles = _role_lookup(agents)

    backlog_id = make_id("backlog")
    rows: List[Dict[str, Any]] = []
    phase_list = workflow.get("phases", [])
    sprint_total = max(1, sprint_count)

    for phase_idx, phase in enumerate(phase_list):
        sprint_no = min(sprint_total, phase_idx + 1)
        for role_id in phase.get("roles", []):
            role = roles[role_id]
            actions = role.get("responsibilities", [])
            for index, action in enumerate(actions[:2]):
                rows.append(
                    {
                        "item_id": make_id("item"),
                        "sprint": sprint_no,
                        "phase_id": phase.get("id"),
                        "owner": role["title"],
                        "role_id": role_id,
                        "task": action,
                        "priority": "P1" if index == 0 else "P2",
                        "status": "todo",
                    }
                )

    return {
        "backlog_id": backlog_id,
        "project_name": project_name,
        "created_at": now_iso(),
        "sprint_count": sprint_total,
        "items": rows,
    }
