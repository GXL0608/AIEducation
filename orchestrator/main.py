#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def build_role_lookup(agents_data: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    roles = agents_data.get("roles", [])
    return {role["id"]: role for role in roles}


def validate_workflow(role_lookup: Dict[str, Dict[str, Any]], workflow_data: Dict[str, Any]) -> None:
    missing_roles: List[str] = []
    for phase in workflow_data.get("phases", []):
        for role_id in phase.get("roles", []):
            if role_id not in role_lookup:
                missing_roles.append(role_id)
    if missing_roles:
        deduped = sorted(set(missing_roles))
        raise ValueError(f"workflow references unknown role ids: {deduped}")


def build_kickoff_packet(
    context_text: str,
    role_lookup: Dict[str, Dict[str, Any]],
    workflow_data: Dict[str, Any],
) -> str:
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines: List[str] = []

    lines.append("# AI Education System Kickoff Packet")
    lines.append("")
    lines.append(f"- Generated at: {now}")
    lines.append(f"- Workflow: {workflow_data.get('name', 'N/A')}")
    lines.append("")
    lines.append("## Seed Context")
    lines.append("")
    lines.append(context_text.strip())
    lines.append("")

    for phase in workflow_data.get("phases", []):
        phase_name = phase.get("name", "Unnamed Phase")
        phase_id = phase.get("id", "unknown")
        lines.append(f"## {phase_id} | {phase_name}")
        lines.append("")
        lines.append("### Expected Outputs")
        for item in phase.get("outputs", []):
            lines.append(f"- {item}")
        lines.append("")
        lines.append("### Role Actions")
        for role_id in phase.get("roles", []):
            role = role_lookup[role_id]
            lines.append(f"#### {role['title']} (`{role_id}`)")
            lines.append(f"- Mission: {role['mission']}")
            lines.append("- First Actions:")
            for action in role.get("responsibilities", [])[:3]:
                lines.append(f"  - {action}")
            lines.append("- Stage Outputs:")
            for out in role.get("outputs", [])[:2]:
                lines.append(f"  - {out}")
            lines.append("")

    gate = workflow_data.get("review_gate", {})
    lines.append("## Review Gate")
    lines.append("")
    lines.append(f"- Owner: {gate.get('owner', 'N/A')}")
    lines.append("- Rules:")
    for rule in gate.get("rules", []):
        lines.append(f"- {rule}")
    lines.append("")

    return "\n".join(lines)


def build_task_list(
    role_lookup: Dict[str, Dict[str, Any]],
    workflow_data: Dict[str, Any],
) -> List[Dict[str, Any]]:
    tasks: List[Dict[str, Any]] = []
    for phase in workflow_data.get("phases", []):
        phase_id = phase.get("id")
        phase_name = phase.get("name")
        stage_outputs = phase.get("outputs", [])
        for role_id in phase.get("roles", []):
            role = role_lookup[role_id]
            first_action = role.get("responsibilities", ["Define pending actions"])[0]
            tasks.append(
                {
                    "phase_id": phase_id,
                    "phase_name": phase_name,
                    "role_id": role_id,
                    "role_title": role.get("title"),
                    "first_action": first_action,
                    "acceptance_outputs": stage_outputs,
                }
            )
    return tasks


def run_bootstrap(
    context_path: Path,
    agents_path: Path,
    workflow_path: Path,
    output_dir: Path,
) -> Tuple[Path, Path]:
    context_text = load_text(context_path)
    agents_data = load_json(agents_path)
    workflow_data = load_json(workflow_path)

    role_lookup = build_role_lookup(agents_data)
    validate_workflow(role_lookup, workflow_data)

    packet = build_kickoff_packet(context_text, role_lookup, workflow_data)
    tasks = build_task_list(role_lookup, workflow_data)

    output_dir.mkdir(parents=True, exist_ok=True)
    packet_path = output_dir / "kickoff_packet.md"
    tasks_path = output_dir / "tasks.json"

    packet_path.write_text(packet, encoding="utf-8")
    tasks_path.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")
    return packet_path, tasks_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Bootstrap multi-agent education system workflow")
    parser.add_argument("--context", required=True, help="Path to cleaned seed prompt file")
    parser.add_argument("--agents", required=True, help="Path to agents JSON")
    parser.add_argument("--workflow", required=True, help="Path to workflow JSON")
    parser.add_argument("--output", default="outputs", help="Output directory")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    context_path = Path(args.context)
    agents_path = Path(args.agents)
    workflow_path = Path(args.workflow)
    output_dir = Path(args.output)

    packet_path, tasks_path = run_bootstrap(context_path, agents_path, workflow_path, output_dir)
    print(f"Generated: {packet_path}")
    print(f"Generated: {tasks_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
