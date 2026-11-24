"""第2章 2.3.3 — 流式输出聊天程序。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.llm import chat_stream, get_model

SYSTEM_PROMPT = "你是一个专业、清晰、耐心的 AI 助手。"


def main():
    user_input = input("请输入问题: ").strip()
    if not user_input:
        print("输入不能为空")
        return

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_input},
    ]

    print(f"\nAI（流式，{get_model()}）: ", end="", flush=True)
    full_answer = ""
    for token in chat_stream(messages):
        print(token, end="", flush=True)
        full_answer += token
    print(f"\n\n[共 {len(full_answer)} 字]")


if __name__ == "__main__":
    main()
