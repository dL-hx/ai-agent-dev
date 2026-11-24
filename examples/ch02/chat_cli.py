"""第2章 2.3.2 — 命令行聊天程序。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.llm import chat, get_model

SYSTEM_PROMPT = "你是一个专业、清晰、耐心的 AI 助手。"


def main():
    print(f"命令行聊天（模型: {get_model()}，输入 quit 退出）")
    history: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        user_input = input("\n你: ").strip()
        if not user_input or user_input.lower() in {"quit", "exit", "q"}:
            print("再见！")
            break

        history.append({"role": "user", "content": user_input})
        answer = chat(history)
        history.append({"role": "assistant", "content": answer})
        print(f"\nAI: {answer}")


if __name__ == "__main__":
    main()
