"""
融合了rag 和工具调用的版本实现
"""
import os
import json
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url=os.getenv('DASHSCOPE_BASE_URL')
)
model_name = os.getenv('DASHSCOPE_MODEL', 'qwen-turbo')

# ================= 1. 极简 RAG 初始化 =================
# 使用你之前的切分和 Chroma 代码，这里直接建一个内存版的 demo 知识库
print("正在初始化知识库...")
embedding_fn = SentenceTransformer('./models/bge-small-zh-v1.5') # 替换为你的模型路径
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name="demo_rag")

chunks = [
    "AI Agent 是一种能够理解任务目标，调用工具并完成任务的软件系统。",
    "RAG可以让大模型在回答问题前先检索外部知识库。",
    "Embedding 用于将文本转换成向量表示。"
]
collection.add(
    documents=chunks,
    ids=[f"id_{i}" for i in range(len(chunks))],
    embeddings=embedding_fn.encode(chunks).tolist()
)

# ================= 2. 定义工具 =================
def search_rag(query: str) -> str:
    """RAG 检索工具"""
    res = collection.query(query_texts=[query], n_results=1)
    if not res['documents'][0]:
        return "未找到相关资料"
    # 返回带引用的内容
    return f"[引用1] {res['documents'][0][0]}"

def calculate(expression: str) -> str:
    """计算器工具"""
    try:
        return str(eval(expression))
    except:
        return "计算错误"

TOOLS = {"search_rag": search_rag, "calculate": calculate}

tool_schemas = [
    {
        "type": "function",
        "function": {
            "name": "search_rag",
            "description": "检索本地知识库，获取AI Agent或RAG相关的信息",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "执行数学计算",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"]
            }
        }
    }
]

# ================= 3. 流式 Agent 主循环 =================
def run_stream_agent(messages, max_turns=5):
    for turn in range(max_turns):
        try:
            # 请求模型，开启流式
            stream = client.chat.completions.create(
                model=model_name,
                messages=messages,
                tools=tool_schemas,
                tool_choice='auto',
                stream=True,
                temperature=0.3
            )
            print('助手: ', end='', flush=True)

            full_answer = ''
            tool_calls_buffer = {}

            # 遍历流式片段
            for chunk in stream:
                delta = chunk.choices[0].delta
                
                # 1. 处理文本片段 (照搬你的逻辑)
                if delta.content:
                    print(delta.content, end='', flush=True)
                    full_answer += delta.content
                
                # 2. 处理工具调用片段 (流式返回的 JSON 字符串需要拼接)
                if delta.tool_calls:
                    for tc in delta.tool_calls:
                        idx = tc.index
                        if idx not in tool_calls_buffer:
                            tool_calls_buffer[idx] = {"id": tc.id, "name": tc.function.name, "arguments": ""}
                        if tc.function.arguments:
                            tool_calls_buffer[idx]["arguments"] += tc.function.arguments
            print()

            # 构建助手的消息准备追加
            assistant_msg = {"role": "assistant", "content": full_answer}
            if tool_calls_buffer:
                assistant_msg["tool_calls"] = [
                    {"id": b["id"], "type": "function", "function": {"name": b["name"], "arguments": b["arguments"]}}
                    for b in tool_calls_buffer.values()
                ]
            messages.append(assistant_msg)

            # 3. 判断是否结束（没有工具调用说明回答完毕）
            if not tool_calls_buffer:
                break

            # 4. 执行工具并将结果追加到 messages
            for b in tool_calls_buffer.values():
                args = json.loads(b["arguments"]) if b["arguments"] else {}
                print(f"\n[系统] 正在执行工具: {b['name']}({args})")
                
                # 执行本地工具
                result = TOOLS[b["name"]](**args)
                print(f"[系统] 工具返回: {result}")
                
                messages.append({
                    "role": "tool",
                    "tool_call_id": b["id"],
                    "content": str(result)
                })
                
        except Exception as e:
            print(f'\n助手: 模型调用失败, 错误信息: {e}')
            break

# ================= 4. 运行测试 =================
if __name__ == "__main__":
    messages = [
        {'role': 'system', 'content': '你是一个智能助手。请严格基于工具返回的[引用1]内容回答，并标明引用。'},
        {'role': 'user', 'content': '什么是 RAG？顺便帮我算下 23*2 等于多少？'}
    ]
    
    run_stream_agent(messages)