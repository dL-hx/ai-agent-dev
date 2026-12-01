"""统一运行入口：python examples/run_demo.py <示例编号>

示例：
    python examples/run_demo.py --list
    python examples/run_demo.py 1
    python examples/run_demo.py 2
    python examples/run_demo.py 3-plan
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent

DEMOS = {
    "2-chat": {"script": "ch02/chat_cli.py", "desc": "命令行聊天"},
    "2-multichat": {"script": "ch02/multichat_cli.py", "desc": "多轮命令行聊天"},
    "2-multichat-robust": {"script": "ch02/multichat_robust_cli.py", "desc": "多轮命令行聊天（try/except 异常处理与输入控制）"},
    "2-stream": {"script": "ch02/stream_chat.py", "desc": "流式输出"},
    "2-system_promt": {"script": "ch02/system_promt.py", "desc": "系统提示词使用"},
    "2-simple_agent": {"script": "ch02/simple_agent.py", "desc": "最小Agent 程序"},

    "3-plan": {"script": "ch03/schemas_demo.py", "desc": "学习计划生成 Agent"},
    "3-plan-demo": {"script": "ch03/run_study_plan.py", "desc": "学习计划生成 Agent"},
    "3-plan-api": {"script": "ch03/study_plan_api.py", "desc": "学习计划 (创建API接口) "},
    "3-plan-generate_structured_plan": {"script": "ch03/demo/generate_structured_plan.py", "desc": "结构化学习计划生成"},
    "3-plan-generate_structured_plan-api": {"script": "ch03/demo/generate_structured_plan_api.py", "desc": "结构化学习计划API 接口能力"},
}

CH01_DEMOS = {
    "1-main": {
        "cmd": [sys.executable, "examples/ch01/main.py"],
        "desc": "第1章原有入口程序",
    },
    "1-api": {
        "cmd": [sys.executable, "-m", "uvicorn", "examples.ch01.api_server:app",
                "--reload", "--host", "127.0.0.1", "--port", "8000"],
        "desc": "第1章原有 FastAPI 服务",
    },
    "1-web": {
        "cmd": [sys.executable, "-m", "streamlit", "run", "examples/ch01/web_app.py"],
        "desc": "第1章原有 Streamlit 页面",
    },
}


def main():
    parser = argparse.ArgumentParser(description="运行各章示例")
    parser.add_argument("chapter", nargs="?", help="示例编号，如 1、2-chat、3-plan")
    parser.add_argument("--list", action="store_true", help="列出所有示例")
    args = parser.parse_args()

    if args.list or not args.chapter:
        print("可用示例：\n")
        for key, info in DEMOS.items():
            print(f"  {key:10} {info['desc']}")
        print("\n第1章原有示例：")
        for key, info in CH01_DEMOS.items():
            print(f"  {key:10} {info['desc']}")
        return

    if args.chapter in CH01_DEMOS:
        info = CH01_DEMOS[args.chapter]
        print(f"运行: {info['desc']}")
        subprocess.run(info["cmd"], cwd=PROJECT)
        return

    if args.chapter not in DEMOS:
        print(f"未知示例: {args.chapter}，使用 --list 查看")
        sys.exit(1)

    info = DEMOS[args.chapter]
    print(f"运行: {info['desc']}")
    subprocess.run([sys.executable, str(ROOT / info["script"])], cwd=PROJECT)


if __name__ == "__main__":
    main()
