from __future__ import annotations

from .models import MentorReply


STAGE_GUIDANCE = {
    "problem": (
        "先把研究对象、场景、痛点和可测指标明确成一句问题定义。",
        "输出 1 页问题定义卡（背景、问题、价值、指标）。",
    ),
    "literature": (
        "建立文献矩阵：方法、数据、结论、局限四列，优先近三年关键论文。",
        "输出文献矩阵表和 3 条研究空白。",
    ),
    "method": (
        "明确变量、对照组、评估指标和可复现流程，先做最小实验。",
        "输出实验设计表（数据、步骤、指标、风险）。",
    ),
    "writing": (
        "按问题-方法-结果-讨论结构写作，确保每节有证据支撑。",
        "输出论文提纲与摘要初稿。",
    ),
}


def build_mentor_reply(learner_id: str, topic: str, stage: str) -> MentorReply:
    stage_key = stage.strip().lower()
    guidance, deliverable = STAGE_GUIDANCE.get(
        stage_key,
        (
            "先把当前阶段拆成可验证步骤，并定义完成标准。",
            "输出阶段计划和验收标准。",
        ),
    )
    return MentorReply(
        learner_id=learner_id,
        topic=topic.strip(),
        stage=stage_key,
        guidance=f"科研导师建议：{guidance}",
        deliverable=deliverable,
    )
