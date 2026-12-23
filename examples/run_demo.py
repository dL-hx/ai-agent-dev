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

    "4-tool-call": {"script": "ch04/tool_call_demo.py", "desc": "工具调用 demo"},
    "4-tool_api": {"script": "ch04/tool_api.py", "desc": "工具封装API接口"},
    "4-tool_naming": {"script": "ch04/tool_naming_demo.py", "desc": "工具名称,描述与参数理解"},
    "4-file_tool_agent": {"script": "ch04/file_tool_agent.py", "desc": "文件读取工具接入大模型调用 Agent"},
    "4-calculator_agent": {"script": "ch04\calculator_agent\calculator_agent.py", "desc": "计算器工具Agent"},
    "4-datetime_agent": {"script": "ch04\datetime_agent\datetime_agent.py", "desc": "时间日期Agent"},
    "4-file_agent": {"script": "ch04\file_agent\file_agent.py", "desc": "文件读取工具 Agent"},
    "4-db_agent": {"script": "ch04\db_agent\db_agent.py", "desc": "数据库查询Agent"},

    '4-safe_file_tool': {"script": "ch04\safe_file_tool\safe_file_tool.py", "desc": "工具的调用控制"},
    '4-safe_file_tool_log': {"script": "ch04\safe_file_tool\safe_file_tool_log.py", "desc": "工具的日志记录"},
    "4-multi_tool_agent": {"script": "ch04/multi_tool_agent/multi_tool_agent.py", "desc": "Agent多工具协同 实战"},
    "4-en_multi_tool_agent": {"script": "ch04/multi_tool_agent/en_multi_tool_agent.py", "desc": "Agent多工具协同-增加工具调用上限与异常兜底"},
    "4-api_server": {"script": "ch04/multi_tool_agent/api_server.py", "desc": "Agent多工具协同-封装api服务"},


    "5": {"script": "ch05/document_parser.py", "mock": True, "desc": "文档切分"},
    "5-build_chunks": {"script": "ch05/build_chunks.py", "mock": True, "desc": "结构化切分结果"},
    "5-document_api": {"script": "ch05/document_api.py", "mock": True, "desc": "文档解析接口调用能力"},
    "5-manu_cos_thea": {"script": "ch05/manu_cos_thea.py", "mock": True, "desc": "手写余弦相似度"},
    "5-embedding_rag": {"script": "ch05/embedding_rag.py", "mock": True, "desc": "emabedding向量检索对比手写相似度"},
    "5-faiss_demo": {"script": "ch05/faiss_demo.py", "mock": True, "desc": "faiss_demo安装初始化"},
    "5-chunk_setting": {"script": "ch05/chunk_setting.py", "mock": True, "desc": "chunk大小设置"},
    "5-pdf_agent": {"script": "ch05/pdf_agent/pdf_agent.py", "mock": True, "desc": "pdf问答问答Agent实现"},
    "5-rag_agent": {"script": "ch05/rag_agent.py", "mock": True, "desc": "rag Agent实现"},
    "5-en_rag_agent": {"script": "ch05/en_rag_agent.py", "mock": True, "desc": "工程写法 rag Agent实现"},
    "5-rag_agent_pro": {"script": "ch05/rag_agent_pro.py", "mock": True, "desc": "rag_agent_pro.py"},
    "5-strem_rag_tool_agent": {"script": "ch05/strem_rag_tool_agent/strem_rag_tool_agent.py", "mock": True, "desc": "融合了rag 和工具调用的版本实现"},

    
    # "5": {"script": "ch05/document_parser.py", "mock": True, "desc": "文档切分"},
    # "5-rag": {"script": "ch05/rag_agent.py", "mock": False, "desc": "RAG 问答 Agent"},
    # "6": {"script": "ch06/memory_agent.py", "mock": False, "desc": "带记忆学习助手"},
    "7-report_workflow": {"script": "ch07/report_workflow.py", "mock": True, "desc": "报告工作流-1"},
    "7-workflow_agent": {"script": "ch07/workflow_agent.py", "mock": True, "desc": "报告工作流-2"},
    "7-plan_tip_model": {"script": "ch07/plan_tip_model.py", "mock": True, "desc": "提示链，路由，计划模式"},
    "7-multi_workflow_agent": {"script": "ch07/multi_workflow_agent.py", "mock": True, "desc": "多工作流智能体"},
    "7-create_workflow_agent-1": {"script": "ch07/create_workflow_agent-1.py", "mock": True, "desc": "报告生成工作流Agent-1"},
    "7-create_workflow_agent-2": {"script": "ch07/create_workflow_agent-1.py", "mock": True, "desc": "报告生成工作流Agent与llm结合"},

    # "8": {"script": "ch08/multi_agent_research.py", "mock": True, "desc": "多 Agent 协作"},
    # "9": {"script": "ch09/autonomous_planner.py", "mock": True, "desc": "自主任务规划"},
    # "10": {"script": "ch10/agent_service.py", "mock": False, "desc": "FastAPI 服务（需 uvicorn）"},
    # "12": {"script": "ch12/research_system.py", "mock": True, "desc": "多 Agent 调研系统"},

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
    parser.add_argument("chapter", nargs="?", help="示例编号,如 1、2-chat、3-plan")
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
        print(f"未知示例: {args.chapter},使用 --list 查看")
        sys.exit(1)

    info = DEMOS[args.chapter]
    print(f"运行: {info['desc']}")
    subprocess.run([sys.executable, str(ROOT / info["script"])], cwd=PROJECT)


if __name__ == "__main__":
    main()
