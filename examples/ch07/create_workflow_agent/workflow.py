from __future__ import annotations

from agent import WorkflowAgent


class QualityGate:
    """确定性质量门禁。"""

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
    """任务编排器：控制执行顺序、重试与兜底。"""

    def __init__(self, max_retry: int = 1):
        self.agent = WorkflowAgent()
        self.quality_gate = QualityGate()
        self.max_retry = max_retry

    def run(self, user_input: str) -> dict:
        state = self.agent.analyze_requirement(user_input)

        if state.get("need_search", True):
            state = self.agent.search_materials(state)
        else:
            state["materials"] = []

        state = self.agent.build_outline(state)
        state["report"] = {}

        for section in state["outline"]:
            feedback = ""
            content = ""
            check = {"passed": False, "reason": ""}

            for _ in range(self.max_retry + 1):
                content = self.agent.write_section(state, section, feedback)
                check = self.quality_gate.check(section, content)
                print("检查结果:", check["reason"])
                if check["passed"]:
                    break
                feedback = check["reason"]

            if not check["passed"]:
                content += " 补充该部分的关键机制、输入输出关系与落地方式。"

            state["report"][section] = content
            print("-" * 40)

        state = self.agent.compose_report(state)
        return state