"""
第4章 4.1 工具调用  demo

4.1 单工具、两次调用（当前代码）      ← 把原理讲透
4.2 多工具 + 注册表分发
4.3 多轮 Agent 循环（while + tool_calls 判断）
4.4 并行工具调用 + 异常回填
4.5 schema 自动化 + 参数校验
4.6 引入框架（LangChain / OpenAI Agents SDK）做对照
4.7 安全、可观测性、Human-in-the-loop



这段程序体现的核心原理
可以概括为：

LLM 负责规划和决策,程序负责执行工具,工具结果再回填给 LLM 做总结。

也就是一个最小的 Agent 工具调用循环：

----
用户问题
  ↓
LLM 判断是否需要工具
  ↓
返回 tool_calls
  ↓
程序执行本地函数
  ↓
得到 tool_result
  ↓
把 tool_result 追加到 messages
  ↓
再次调用 LLM
  ↓
LLM 生成最终自然语言回答
这类似：

----
规划 Plan
  → 行动 Act
  → 观察 Observation
  → 总结 Answer
也是 Function Calling / Tool Calling Agent 的基本原理。


"""


import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from tool_schema import add_tool_schema

load_dotenv()

client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

model_name = os.getenv('DASHSCOPE_MODEL')


# 定义工具函数
def calculator_add(a: int, b:int) -> dict:
    return {
        'success': 'True',
        'operation': 'add',
        'a': a,
        'b': b,
        'result' : a + b
    }


messages = [
            {'role': 'system', 'content': '你是一个可以调用工具完成计算任务的Agent'},
            {'role': 'user', 'content': '帮我计算23 加 58'}
        ]


response = client.chat.completions.create(
    model = model_name,
    messages = messages,
    tools = [add_tool_schema],
    tool_choice='auto'
)

# 模型返回消息
message  = response.choices[0].message
print('模型返回消息：')
print(message)

# 运行命令
# python tool_call_demo.py

# 由程序真正执行工具函数, 继续补充代码
tool_call = message.tool_calls[0]
tool_name = tool_call.function.name
tool_args = json.loads(tool_call.function.arguments)

if tool_name == 'calculator_add':
    tool_result = calculator_add(**tool_args)
else:
    tool_result = {
        'success': False,
        'error': f'未知工具：{tool_name}'
    }


print('工具执行结果：')
print(tool_result) # {'success': 'True', 'operation': 'add', 'a': 23, 'b': 58, 'result': 81}


# 需要将模型返回形成自然语言回复, ----》 Agent--->工具结果转化为用户可读的内容,再次把工具执行结果发给模型
messages.append(message)

messages.append({
    'role': 'tool',
    'tool_call_id': tool_call.id,
    'content': json.dumps(tool_result, ensure_ascii=False)
})

final_response = client.chat.completions.create(
    model = model_name,
    messages = messages,
    temperature = 0.3
)


# 4. 完成任务的输出过程
answer = final_response.choices[0].message.content

print(f'Agent最终回答')
print(f'{answer}')