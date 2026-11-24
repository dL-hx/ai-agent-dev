"""第2章 2.4 — 最小 Agent 程序（系统提示词 + 对话历史）。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.llm import chat

SYSTEM_PROMPT = (
    "你是一个 AI Agent 入门学习助手，回答要清晰、准确，"
    "并尽量结合例子说明。"
)


class SimpleAgent:
    def __init__(self, system_prompt: str = SYSTEM_PROMPT):
        self.messages: list[dict] = [{"role": "system", "content": system_prompt}]

    def run(self, user_input: str) -> str:
        self.messages.append({"role": "user", "content": user_input})
        answer = chat(self.messages)
        self.messages.append({"role": "assistant", "content": answer})
        return answer

    def history_count(self) -> int:
        return len([m for m in self.messages if m["role"] != "system"])


def main():
    agent = SimpleAgent()
    questions = [
        "解释什么是 AI Agent。",
        "它和普通聊天机器人有什么区别？",
    ]

    for q in questions:
        print(f"\n用户: {q}")
        answer = agent.run(q)
        print(f"Agent: {answer}")

    print(f"\n对话轮数: {agent.history_count() // 2}")


if __name__ == "__main__":
    main()
