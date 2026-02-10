from __future__ import annotations

from .models import TutorReply


def build_tutor_reply(learner_id: str, subject: str, message: str) -> TutorReply:
    normalized = subject.strip().lower()
    question = message.strip()

    if normalized == "math":
        reply = (
            "数学导师建议：先把题目转成已知量、未知量和约束关系，再分步求解。"
            f"你当前问题“{question}”建议先写出公式，再做代入和验算。"
        )
        next_action = "完成 3 道同类题并记录每步理由。"
    elif normalized == "english":
        reply = (
            "英语导师建议：先判断题目任务（主旨/细节/推断），再定位证据句。"
            f"针对“{question}”，请先给出 2 句 paraphrase 再写结论。"
        )
        next_action = "写一段 120 词短文，并进行语法与逻辑自检。"
    else:
        reply = (
            "通用导师建议：先定义目标、约束与评价标准，再执行最小可验证步骤。"
            f"你提出的“{question}”可以先做 1 次小样验证。"
        )
        next_action = "提交一次小规模验证结果和复盘。"

    return TutorReply(
        learner_id=learner_id,
        subject=normalized,
        reply=reply,
        next_action=next_action,
    )
