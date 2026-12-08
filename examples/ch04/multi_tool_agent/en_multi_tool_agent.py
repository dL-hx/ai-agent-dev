"""
加强版本 体现 Agent多工具协同 —— 精简生产级主逻辑（非流式版）
保留：多轮循环、防死循环、参数校验、异常兜底
摒弃：流式SSE、复杂元数据、UI状态推送
"""

import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from tools_registry import TOOLS, tool_schemas

load_dotenv()

client = OpenAI(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url=os.getenv('DASHSCOPE_BASE_URL')
)
model_name = os.getenv('DASHSCOPE_MODEL')

MAX_TURNS = 5  # 工具调用循环上限

# 提前提取 schema，用于参数校验
TOOL_PARAMS = {t["function"]["name"]: t["function"]["parameters"] for t in tool_schemas}


def parse_and_validate(tool_name, raw_args):
    """解析并校验参数，失败返回 (None, 错误信息)"""
    params = TOOL_PARAMS.get(tool_name)
    if not params:
        return None, f"未知工具：{tool_name}"

    try:
        args = json.loads(raw_args) if raw_args and raw_args.strip() else {}
    except json.JSONDecodeError as e:
        return None, f"参数不是合法 JSON：{e}"

    # 必填校验
    required = params.get("required", [])
    missing = [k for k in required if k not in args]
    if missing:
        return None, f"缺少必填参数：{missing}"

    return args, None


def run_agent(messages: list) -> tuple[str, list]:
    """执行 Agent 循环，返回最终答案和完整的 messages"""
    
    for turn in range(1, MAX_TURNS + 1):
        print(f"\n--- 第 {turn} 轮请求模型 ---")
        
        # 1. 请求模型（加上简单的重试兜底）
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=messages,
                tools=tool_schemas,
                tool_choice='auto'
            )
        except Exception as e:
            return f"调用模型失败：{e}", messages

        message = response.choices[0].message

        # 2. 没有工具调用，说明模型思考完毕，直接返回答案
        if not message.tool_calls:
            messages.append(message)
            return message.content or "任务完成（无文本返回）", messages

        # 3. 有工具调用，保留 assistant 消息
        print(f"模型决定调用 {len(message.tool_calls)} 个工具")
        messages.append(message)

        # 4. 遍历执行所有工具
        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name
            raw_args = tool_call.function.arguments
            
            # 4.1 解析并校验参数
            tool_args, err = parse_and_validate(tool_name, raw_args)
            
            if err:
                print(f"[{tool_name}] 参数校验失败：{err}")
                tool_result = {"success": False, "error": err}
            else:
                # 4.2 执行本地函数（带异常兜底，防止工具崩溃拖垮 Agent）
                tool_func = TOOLS.get(tool_name)
                try:
                    print(f"[{tool_name}] 执行中，参数：{tool_args}")
                    tool_result = tool_func(**tool_args) if tool_func else {"success": False, "error": "未知工具"}
                    print(f"[{tool_name}] 执行成功：{tool_result}")
                except Exception as e:
                    print(f"[{tool_name}] 执行异常：{e}")
                    tool_result = {"success": False, "error": f"工具内部异常：{e}"}

            # 4.3 把结果拼回 messages，让模型下一轮能看到
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result, ensure_ascii=False)
            })
            
    # 如果 for 循环正常走完（没有 return），说明达到了 MAX_TURNS
    return "工具调用次数已达上限，任务未能彻底完成，请尝试拆分问题。", messages


# ================= 运行入口 =================
if __name__ == "__main__":
    # 初始化对话
    chat_messages = [
        {'role': 'system', 'content': '你是一个个人助理Agent'},
        # 注意：合并成一条 user 消息，模型响应更准
        {'role': 'user', 'content': '今天日期是几月几日？顺便计算23+58；然后读取 data/note.txt 并总结。'}
    ]

    # 运行
    answer, final_messages = run_agent(chat_messages)
    
    print("\n" + "="*30)
    print("Agent 最终回答：")
    print(answer)