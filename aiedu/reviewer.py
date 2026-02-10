from __future__ import annotations

from typing import Dict, List

from .models import ReviewDecision


REQUIRED_CHECKS = {
    "tests_passed": "自动化测试必须全部通过",
    "p0_closed": "P0 缺陷必须清零",
    "rollback_ready": "必须存在可执行回滚方案",
    "observability_ready": "关键链路可观测必须就绪",
}


def gate_check(release_id: str, checks: List[Dict[str, object]]) -> ReviewDecision:
    check_map = {str(item.get("name", "")): bool(item.get("status")) for item in checks}
    findings: List[str] = []

    for key, desc in REQUIRED_CHECKS.items():
        if not check_map.get(key, False):
            findings.append(f"{key} 未通过：{desc}")

    if findings:
        return ReviewDecision(
            release_id=release_id,
            status="rejected",
            findings=findings,
            decision_reason="高压审查员打回：存在关键门禁未通过项。",
        )

    return ReviewDecision(
        release_id=release_id,
        status="approved",
        findings=[],
        decision_reason="高压审查员放行：核心门禁全部通过。",
    )
