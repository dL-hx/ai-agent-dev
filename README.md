# AI Agent 开发实战（第 1–3 章）

本项目按《从零开发 AI Agent》配套源代码的组织方式重构：第一天的手写代码原样保留,只把位置移到 `examples/ch01/`,内容未做任何修改；第 2、3 章为新增示例。

## 导出.venv环境依赖,运行 生成一个包含完整依赖树的  
```shell
$   python -m pipdeptree --depth 0 --freeze > requirements.in
$   python -m piptools compile requirements.in -o requirements.txt
```
## 目录结构

```
ai-agent-dev/
├── data/chroma/             # Chroma 本地持久化数据（自动生成）
├── examples/
│   ├── run_demo.py          # 统一运行入口
│   ├── common/
│   │   ├── __init__.py
│   │   └── llm.py           # 共享的大模型调用封装
│   ├── ch01/
│   │   ├── __init__.py
│   │   ├── main.py          # 原有手写代码：SDK 调用 / Pydantic / Chroma
│   │   ├── api_server.py    # 原有手写代码：FastAPI 聊天服务
│   │   └── web_app.py       # 原有手写代码：Streamlit 页面
│   ├── ch02/
│   │   ├── __init__.py
│   │   ├── chat_cli.py      # 命令行聊天
│   │   ├── stream_chat.py   # 流式输出
│   │   └── simple_agent.py  # 最小 Agent（系统提示词 + 对话历史）
│   └── ch03/
│       ├── __init__.py
│       ├── schemas.py       # Pydantic 结构化模型（离线）
│       └── study_plan_agent.py  # 结构化 JSON 输出的学习计划 Agent
├── .env.example             # 环境变量模板
├── pyproject.toml           # uv 依赖声明
└── uv.lock                  # 依赖锁文件
```

## 环境准备

需要 Python 3.12+ 与 [uv](https://docs.astral.sh/uv/)。

```powershell
cd c:\Users\Lenovo\Desktop\ai-agent-dev
uv sync
copy .env.example .env
```

编辑 `.env` 填入通义千问 DashScope 密钥：

```dotenv
DASHSCOPE_API_KEY=你的密钥
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
DASHSCOPE_MODEL=qwen-flash
```

`examples/common/llm.py` 优先读取 `DASHSCOPE_*`,也兼容 `OPENAI_API_KEY` / `OPENAI_BASE_URL` / `OPENAI_MODEL`。`.env` 含真实密钥,提交前请确认未被纳入版本控制。

## 快速开始

```powershell
# 查看全部示例
python examples/run_demo.py --list

# 无需 API Key
python examples/run_demo.py 3

# 需要 API Key
python examples/run_demo.py 2
python examples/run_demo.py 2-chat
python examples/run_demo.py 2-stream
python examples/run_demo.py 3-plan
```

第 1 章原有手写代码（已移动到 `examples/ch01/`,内容未改）：

```powershell
python examples/ch01/main.py

uvicorn examples.ch01.api_server:app --reload --host 127.0.0.1 --port 8000
streamlit run examples/ch01/web_app.py
```

FastAPI 服务启动后可访问 `http://127.0.0.1:8000/docs` 调试 `/chat` 接口；Streamlit 页面默认在 `http://localhost:8501`。由于原代码使用相对路径,`data/chroma/` 与 `.env` 仍从项目根目录读取,请始终在项目根目录运行命令。

## 章节对照表

| 章节 | 示例文件 | 说明 | 需 API Key |
|------|----------|------|------------|
| 第1章 | `examples/ch01/main.py` | 原有手写代码：SDK 调用、Pydantic、Chroma | 部分 |
| 第1章 | `examples/ch01/api_server.py` / `web_app.py` | 原有手写代码：FastAPI 服务与 Streamlit 页面 | 是 |
| 第2章 | `examples/ch02/chat_cli.py` | 带历史的多轮命令行聊天 | 是 |
| 第2章 | `examples/ch02/stream_chat.py` | 流式输出 | 是 |
| 第2章 | `examples/ch02/simple_agent.py` | 最小 Agent 类：提示词 + 历史 | 是 |
| 第3章 | `examples/ch03/schemas.py` | Pydantic 结构化输出模型 | 否 |
| 第3章 | `examples/ch03/study_plan_agent.py` | 解析 JSON 并校验为结构化学习计划 | 是 |

## 各章说明

### 第1章 · AI Agent 概述与环境搭建

`main.py`、`api_server.py`、`web_app.py` 是第一天手写代码,原样移动到本章,包含 SDK 调用 `demo_hello_agent()`、Pydantic 任务建模 `demo_lean_task()`、Chroma 的 `add` / `query` 流程 `demo_easy_rag()`,以及 HTTP 服务和可视化页面。

### 第2章 · 大模型对话与最小 Agent

- 三个示例共用 `examples/common/llm.py` 中的 `chat()` 与 `chat_stream()`。
- `chat_cli.py` 维护 `messages` 列表实现多轮对话,输入 `quit` 退出。
- `stream_chat.py` 逐 token 输出,降低首字延迟。
- `simple_agent.py` 把系统提示词与对话历史封装为 `SimpleAgent` 类,是后续工具调用 Agent 的雏形。

### 第3章 · 结构化输出

- `schemas.py` 用 `BaseModel` + `Field` 定义 `DayPlan` / `StudyPlan`,并对字段做约束与校验。
- `study_plan_agent.py` 通过提示词约束模型只输出 JSON,兼容 markdown 代码块包裹,再用 `StudyPlan.model_validate()` 转成对象,结果保存到 `output/study_plan.json`。

## 常见问题

- **提示缺少密钥**：确认项目根目录存在 `.env` 且 `DASHSCOPE_API_KEY` 已填写；`load_dotenv()` 从当前工作目录读取配置,建议始终在项目根目录运行命令。
- **Chroma 首次运行下载嵌入模型**：`examples/ch01/main.py` 中的 `demo_easy_rag()` 使用本地持久化目录 `data/chroma/`；若网络受限,可跳过该演示。
- **Windows 中文乱码**：`examples/ch01/main.py` 已对标准输出做 UTF-8 重配置；若终端仍乱码,可先执行 `chcp 65001`。
