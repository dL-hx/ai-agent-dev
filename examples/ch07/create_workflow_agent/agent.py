from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


from common.llm import chat

def extract_json(raw:str):
    text = raw.strip()
    if "```" in text:
        parts = text.split("```")
        if len(parts) >= 2:
            text = parts[1].replace('json', '', 1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    for left, right in [("{", "}"), ("[", "]")]:
        start, end = text.find(left), text.rfind(right)
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                continue
    raise ValueError(f"无法解析 JSON: {raw[:200]}")



class WorkflowAgent:
    """智能执行器：由 Workflow 调度，负责各节点的 LLM 处理。"""

    def analyze_requirement(self, user_input: str) -> dict:
        print("Agent节点: 解析用户需求")
        prompt = f"""请解析用户报告需求，只输出 JSON 对象：
{{"topic": "报告主题", "need_search": true/false, "target_format": "报告类型"}}

用户需求：{user_input}"""
        try:
            raw = chat([{"role": "user", "content": prompt}], temperature=0.1)
            data = extract_json(raw)
            if not isinstance(data, dict):
                raise ValueError
            return {
                "topic": str(data.get("topic") or user_input).strip(),
                "need_search": bool(data.get("need_search", True)),
                "target_format": str(data.get("target_format") or "技术报告"),
            }
        except Exception:
            return {
                "topic": user_input.strip(),
                "need_search": True,
                "target_format": "技术报告",
            }

    def search_materials(self, state: dict) -> dict:
        print("Agent节点: 选择检索工具并整理资料")
        state["materials"] = [
            "工作流用于组织多阶段任务，控制节点顺序与状态传递。",
            "多 Agent 系统需要任务调度机制与质量检查闭环。",
            "Agent 是工作流的智能执行器，工作流是 Agent 的任务编排器。",
        ]
        return state

    def build_outline(self, state: dict) -> dict:
        print("Agent节点: 根据资料生成提纲")
        material_text = "\n".join(f"- {m}" for m in state.get("materials", []))
        prompt = f"""为主题「{state['topic']}」生成 5-6 个章节标题的大纲。
参考素材：
{material_text}

要求：
1. 只输出 JSON 数组，不要解释，不要 Markdown 代码块。
2. 示例：["背景与发展趋势", "工作流核心结构", "任务调度机制"]
"""
        raw = chat([{"role": "user", "content": prompt}], temperature=0.2)
        outline = extract_json(raw)
        if not isinstance(outline, list) or not outline:
            raise ValueError("大纲为空或格式错误")

        state["outline"] = [str(x).strip() for x in outline if str(x).strip()][:6]
        return state

    def write_section(self, state: dict, section_title: str, feedback: str = "") -> str:
        print(f"Agent节点: 生成章节「{section_title}」")
        material_text = "\n".join(f"- {m}" for m in state.get("materials", []))
        feedback_text = (
            f"\n上一版未通过检查，原因：{feedback}\n请针对性修正。"
            if feedback
            else ""
        )
        prompt = f"""请为主题「{state['topic']}」的章节「{section_title}」撰写 150 字左右的技术分析段落。
参考素材：
{material_text}
{feedback_text}

要求：
1. 正文中必须明确出现章节标题「{section_title}」。
2. 说明其在 Agent 工作流中的作用、运行逻辑和工程价值。
3. 直接输出正文，不要标题和解释。
"""
        return chat([{"role": "user", "content": prompt}], temperature=0.3)

    def compose_report(self, state: dict) -> dict:
        print("Agent节点: 汇总报告")
        report = state.get("report", {})
        lines = [f"# {state['topic']}"]
        for title in state.get("outline", []):
            content = report.get(title, "").strip()
            if content:
                lines.append(f"\n## {title}\n{content}")
        state["draft"] = "\n".join(lines)
        return state

