"""第3章 3.4 — 学习计划生成 Agent（结构化 JSON 输出）。"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch03.schemas import StudyPlan
from common.llm import chat

SYSTEM_PROMPT = """你是学习计划生成 Agent。
请根据用户需求生成 JSON 格式的学习计划，字段包括：
title, subject, level, total_days, days（含 day/topic/knowledge_points/practice_tasks/expected_result）。
只输出 JSON，不要其他文字。"""


def generate_plan(subject: str, level: str, days: int, goal: str) -> StudyPlan:
    user_prompt = (
        f"请生成学习计划：\n"
        f"- 方向: {subject}\n- 基础: {level}\n- 天数: {days}\n- 目标: {goal}"
    )
    raw = chat(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )
    # 提取 JSON（兼容模型包裹 markdown 代码块的情况）
    text = raw.strip()
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    data = json.loads(text.strip())
    return StudyPlan.model_validate(data)


def main():
    plan = generate_plan(
        subject="Python 编程",
        level="零基础",
        days=3,
        goal="掌握 Python 基础语法，并能写出简单命令行程序",
    )
    out = Path("output/study_plan.json")
    out.parent.mkdir(exist_ok=True)
    out.write_text(plan.model_dump_json(indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"学习计划已保存: {out}")
    print(plan.model_dump_json(indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
