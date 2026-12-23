"""
工作流与 Agent 分离版：报告生成工作流。

报告生成工作流 Agent（顺序节点 + 大模型生成 + 质量检查）。

设计原则：
- Workflow 是任务编排器：控制执行顺序、状态传递、质量检查、重试与兜底。
- Agent 是智能执行器：每个节点内部负责理解、生成、整理等需要大模型的能力。
"""
"""工作流与 Agent 分离版：报告生成工作流。

设计原则：
- Workflow 是任务编排器：控制执行顺序、状态传递、质量检查、重试与兜底。
- Agent 是智能执行器：每个节点内部负责理解、生成、整理等需要大模型的能力。
"""


import json
import sys

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.llm import chat


def extract_json(raw: str):
    """从模型输出中尽量提取 JSON 对象或数组。"""
    text = raw.strip()

    if "```" in text:
        parts = text.split("```")
        if len(parts) >= 2:
            text = parts[1].replace("json", "", 1).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 兜底截取
    for left, right in [("{", "}"), ("[", "]")]:
        start, end = text.find(left), text.rfind(right)
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                continue

    raise ValueError(f"无法解析 JSON: {raw[:200]}")


class WorkflowAgent:
    """智能执行器：Workflow 调度的具体智能节点。"""

    def analyze_requirement(self, user_input: str) -> dict:
        print("Agent节点: 解析用户需求")

        prompt = f"""请解析用户报告需求，只输出 JSON 对象：
{{"topic": "报告主题", "need_search": true/false, "target_format": "报告类型"}}

用户需求：{user_input}"""

        try:
            raw = chat([{"role": "user", "content": prompt}], temperature=0.1)
            data = extract_json(raw)
            if not isinstance(data, dict):
                raise ValueError("解析结果不是对象")
            topic = str(data.get("topic") or user_input).strip()
            return {
                "topic": topic,
                "need_search": bool(data.get("need_search", True)),
                "target_format": str(data.get("target_format") or "技术报告"),
            }
        except Exception:
            # 解析失败时降级为确定性兜底，保证工作流继续
            return {
                "topic": user_input.strip(),
                "need_search": True,
                "target_format": "技术报告",
            }

    def search_materials(self, state: dict) -> dict:
        """检索/整理素材节点。

        实际项目中这里可接知识库、搜索工具或业务数据接口；
        当前示例用整理后的本地素材模拟检索结果。
        """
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

    def write_section(
        self,
        state: dict,
        section_title: str,
        feedback: str = "",
    ) -> str:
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


class QualityGate:
    """确定性质量门禁：不依赖大模型，保证基础可控性。"""

    def check(self, section_title: str, content: str) -> dict:
        print(f"检查章节: {section_title}")

        reasons = []
        if len(content.strip()) < 40:
            reasons.append("内容过短")
        if section_title not in content:
            reasons.append("章节主题缺失")

        passed = not reasons
        return {
            "passed": passed,
            "reason": "检查通过" if passed else "；".join(reasons),
        }


class ReportWorkflow:
    """任务编排器：只负责调度、状态、检查、重试与兜底。"""

    def __init__(self, max_retry: int = 1):
        self.agent = WorkflowAgent()
        self.quality_gate = QualityGate()
        self.max_retry = max_retry

    def run(self, user_input: str) -> dict:
        # 1. 需求解析
        state = self.agent.analyze_requirement(user_input)

        # 2. 资料整理
        if state.get("need_search", True):
            state = self.agent.search_materials(state)
        else:
            state["materials"] = []

        # 3. 大纲生成
        state = self.agent.build_outline(state)

        # 4. 逐节生成 + 质量检查 + 失败重试
        state["report"] = {}

        for section in state["outline"]:
            feedback = ""
            content = ""
            check = {"passed": False, "reason": ""}

            for _ in range(self.max_retry + 1):
                content = self.agent.write_section(
                    state=state,
                    section_title=section,
                    feedback=feedback,
                )
                check = self.quality_gate.check(section, content)
                print("检查结果:", check["reason"])

                if check["passed"]:
                    break

                feedback = check["reason"]

            # 重试后仍不通过，做确定性兜底补充
            if not check["passed"]:
                content += " 补充该部分的关键机制、输入输出关系与落地方式。"

            state["report"][section] = content
            print("-" * 40)

        # 5. 汇总报告
        state = self.agent.compose_report(state)
        return state


if __name__ == "__main__":
    workflow = ReportWorkflow(max_retry=1)
    result = workflow.run("写一份Agent工作流设计报告")

    print("最终输出:\n")
    print(result["draft"])