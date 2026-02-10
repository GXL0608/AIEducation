#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List


ROLE_TEMPLATE: Dict[str, str] = {
    "pm": """# 产品经理输出

## 版本目标
- 首版聚焦三类 AI 导师：数学、英语、科研
- 打通主链路：目标输入 -> 计划生成 -> 学习执行 -> 评估反馈

## 范围控制
- 必做：学习计划、导师会话、评估仪表盘、审查门禁
- 延后：支付系统、多人协作课堂、复杂推荐在线训练

## 验收指标
- 首周激活率 >= 60%
- 周任务完成率 >= 70%
- 核心接口可用性 >= 99.9%
""",
    "chief_reviewer": """# 高压审查员输出

## 审查结论
- 当前阶段：有条件放行（若 P0 缺陷为 0）

## 必查项
1. 是否存在不可测需求
2. 是否有可回滚方案
3. 是否定义关键指标采集
4. 是否明确失败处理路径

## 打回规则
- 任一项不满足即打回重做，必须附重做清单与截止时间。
""",
    "systems_strategist": """# 系统策略师输出

## 双轨策略
- 轨道 A（应试）：提分路径、题型诊断、错题修复
- 轨道 B（能力）：项目实践、研究训练、跨学科任务

## 人群分层
- S1：短期考试冲刺
- S2：长期能力构建
- S3：研究型学习者
""",
    "fullstack_architect": """# 全栈架构总监输出

## 架构分层
- 前端应用层：学习工作台与导师会话
- 后端服务层：学习计划、会话、评估、审查
- Agent 层：学科导师、科研导师、审查代理
- 数据层：用户画像、学习记录、评估结果

## 技术边界
- 所有核心能力通过 API 暴露
- 所有关键流程有日志与可观测指标
""",
    "algorithm_engineer": """# 算法工程师输出

## 算法闭环
1. 能力诊断：分学科掌握度建模
2. 任务推荐：按目标和时间预算排序
3. 动态调度：按反馈滚动修正
4. 评估校准：前后测比较学习增益
""",
    "frontend_engineer": """# 前端开发输出

## 页面交付
- 创建学习者
- 学习计划生成
- 学科导师会话
- 科研导师会话
- 学习仪表盘
- 审查门禁页面

## 质量要求
- 移动端可用
- 核心操作 3 步内完成
""",
    "backend_engineer": """# 后端开发输出

## API 完成项
- /api/v1/learners
- /api/v1/learning-plan/generate
- /api/v1/tutor/session
- /api/v1/research/mentor
- /api/v1/evaluation/submit
- /api/v1/dashboard/{learner_id}
- /api/v1/review/gate-check

## 服务要求
- 无状态接口优先
- 数据持久化采用 JSON 存储（原型阶段）
""",
    "qa_engineer": """# 测试工程师输出

## 测试策略
- 单元测试：引擎逻辑与编排逻辑
- 集成测试：API 关键链路
- 回归门禁：发布前必须全绿

## 当前状态
- 核心测试用例已建立并可执行
""",
    "delivery_experience": """# 交付体验负责人输出

## 交付路径
- 首次进入：创建学习者 -> 生成计划 -> 导师对话
- 首周目标：完成 1 次评估并查看仪表盘
- 审查放行后进入发布清单

## 体验指标
- 首周留存
- 学习完成率
- 关键操作成功率
""",
    "competitive_analyst": """# 竞品分析负责人输出

## 对比维度
- 个性化能力
- 提分效果
- 研究训练支持
- 成本效率

## 差异化主张
- 双轨学习闭环（考试 + 能力）
- 高压审查驱动质量门禁
- AI 导师团队替代单导师模式
""",
}


def load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def render_phase_summary(workflow: Dict[str, Any]) -> str:
    lines: List[str] = ["# 阶段执行摘要", ""]
    for phase in workflow.get("phases", []):
        lines.append(f"## {phase.get('id')} {phase.get('name')}")
        lines.append("- 参与角色: " + ", ".join(phase.get("roles", [])))
        lines.append("- 目标输出: " + ", ".join(phase.get("outputs", [])))
        lines.append("")
    return "\n".join(lines)


def render_release_note() -> str:
    return """# 完整交付说明

本成果包提供了可运行原型：
- 多代理团队配置与阶段化流程
- 后端 API 服务与本地持久化
- 前端原型页面
- 核心单元测试与集成测试

结论：系统已具备从定义到交付的完整最小闭环。
"""


def generate_full_pack(agents_path: Path, workflow_path: Path, out_dir: Path) -> List[Path]:
    agents = load_json(agents_path)
    workflow = load_json(workflow_path)
    out_dir.mkdir(parents=True, exist_ok=True)

    generated: List[Path] = []

    for role in agents.get("roles", []):
        role_id = role["id"]
        role_title = role["title"]
        content = ROLE_TEMPLATE.get(
            role_id,
            f"# {role_title} 输出\n\n## 待补充\n- 该角色模板尚未定义。\n",
        )
        path = out_dir / f"{role_id}.md"
        path.write_text(content, encoding="utf-8")
        generated.append(path)

    phase_summary_path = out_dir / "phase_summary.md"
    phase_summary_path.write_text(render_phase_summary(workflow), encoding="utf-8")
    generated.append(phase_summary_path)

    release_path = out_dir / "release_note.md"
    release_path.write_text(render_release_note(), encoding="utf-8")
    generated.append(release_path)
    return generated


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate full multi-agent deliverable pack")
    parser.add_argument("--agents", required=True)
    parser.add_argument("--workflow", required=True)
    parser.add_argument("--output", default="outputs/full_pack")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    files = generate_full_pack(Path(args.agents), Path(args.workflow), Path(args.output))
    for item in files:
        print(f"Generated: {item}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
