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

MAX_TURNS = 5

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

    required = params.get("required", [])
    missing = [k for k in required if k not in args]
    if missing:
        return None, f"缺少必填参数：{missing}"

    return args, None


def run_agent_stream(messages: list):
    """执行流式 Agent 循环，实时打印输出"""
    
    for turn in range(1, MAX_TURNS + 1):
        print(f"\n--- 第 {turn} 轮请求模型 ---")
        
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=messages,
                tools=tool_schemas,
                tool_choice='auto',
                stream=True  # 开启流式
            )
        except Exception as e:
            print(f"\n[错误] 调用模型失败：{e}")
            return

        # 用于收集当前轮次的完整回复
        full_content = ""
        # 用于收集流式返回的工具调用（可能有多个，用 index 区分）
        tool_calls_buffer = {} 
        
        print("模型思考中: ", end="", flush=True)

        # 1. 遍历流式数据块
        for chunk in response:
            delta = chunk.choices[0].delta
            
            # 1.1 处理文本内容（直接输出并累加）
            if delta.content:
                print(delta.content, end="", flush=True)
                full_content += delta.content

            # 1.2 处理工具调用（流式返回的参数需要拼接）
            if delta.tool_calls:
                for tc in delta.tool_calls:
                    idx = tc.index
                    # 初始化工具调用记录
                    if idx not in tool_calls_buffer:
                        tool_calls_buffer[idx] = {
                            "id": tc.id,
                            "name": tc.function.name,
                            "arguments": ""
                        }
                    # 累积分片的 arguments 字符串
                    if tc.function.arguments:
                        tool_calls_buffer[idx]["arguments"] += tc.function.arguments

        print() # 当前轮次流式输出结束换行

        # 2. 将模型的回复加入历史
        assistant_message = {"role": "assistant", "content": full_content}
        if tool_calls_buffer:
            assistant_message["tool_calls"] = [
                {
                    "id": buf["id"],
                    "type": "function",
                    "function": {"name": buf["name"], "arguments": buf["arguments"]}
                } for buf in tool_calls_buffer.values()
            ]
        messages.append(assistant_message)

        # 3. 如果没有工具调用，说明回答完毕，直接返回
        if not tool_calls_buffer:
            return full_content

        # 4. 有工具调用，开始执行本地工具
        print(f"\n[系统] 模型决定调用 {len(tool_calls_buffer)} 个工具")
        
        for buf in tool_calls_buffer.values():
            tool_name = buf["name"]
            raw_args = buf["arguments"]
            
            tool_args, err = parse_and_validate(tool_name, raw_args)
            
            if err:
                print(f"[{tool_name}] 参数校验失败：{err}")
                tool_result = {"success": False, "error": err}
            else:
                tool_func = TOOLS.get(tool_name)
                try:
                    print(f"[{tool_name}] 执行中，参数：{tool_args}")
                    tool_result = tool_func(**tool_args) if tool_func else {"success": False, "error": "未知工具"}
                    print(f"[{tool_name}] 执行结果：{tool_result}")
                except Exception as e:
                    print(f"[{tool_name}] 执行异常：{e}")
                    tool_result = {"success": False, "error": f"工具内部异常：{e}"}

            # 把工具结果拼回 messages
            messages.append({
                "role": "tool",
                "tool_call_id": buf["id"],
                "content": json.dumps(tool_result, ensure_ascii=False)
            })
            
    print("\n[警告] 工具调用次数已达上限，任务未能彻底完成。")
    return "任务终止"


# ================= 运行入口 =================
if __name__ == "__main__":
    chat_messages = [
        {'role': 'system', 'content': '你是一个个人助理Agent'},
        {'role': 'user', 'content': '今天日期是几月几日？顺便计算23+58；然后读取 data/note.txt 并总结。'}
    ]

    print("用户问题：", chat_messages[-1]['content'])
    
    run_agent_stream(chat_messages)