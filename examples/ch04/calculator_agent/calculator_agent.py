r"""
运行:
python examples\ch04\calculator_agent\calculator_agent.py

模型生成参数:
{'a': 23, 'b': 58}
工具执行结果：
{'success': True, 'result': 81}
Agent最终回答
23 加 58 等于 81。



计算器工具Agent虽然简单,但也完整体现了工具Agent的运行机制。 后续时间查询,文件读取, 数据库查询和Http接口调用,
本质上都建立在相同的工具调用流程之上。
----
如果把计算能力封装成 HTTP API,模型侧完全无感知——schema 不变,只是你的执行代码从本地调用变成网络调用：
# 现在：本地函数
if tool_name == 'calculator_add':
    tool_result = calculator_add(**tool_args)

# 封装成 API 后：schema 完全不用改
import requests
if tool_name == 'calculator_add':
    resp = requests.post(
        "http://localhost:8000/tools/calculator_add",
        json=tool_args, timeout=5
    )
    tool_result = resp.json()

----
纯计算、轻量、单 Agent 自用 → 本地函数,别过度设计

已有微服务、要复用给多个 Agent/团队、需要鉴权限流审计、工具重（GPU/数据库/外部系统） → 封装成工具 API,Agent 只做"决策层"

多 Agent 跨语言协作、要形成工具生态 → MCP / 工具平台
"""
# 创建Agent调用文件

# 定义agent
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from calculator_tool import (
    calculator_add,
    calculator_add_schema
)

load_dotenv()

# 1. 配置模型基本信息
client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

model_name = os.getenv('DASHSCOPE_MODEL')


# 2. 设置系统提示词和用户提示词
messages = [
            {'role': 'system', 'content': '你是一个计算Agent'},
            {'role': 'user', 'content': '帮我计算23加58'}
        ]



# 3.调用大模型,得到得到 tool_result

response = client.chat.completions.create(
    model = model_name,
    messages = messages,
    tools = [calculator_add_schema],
    tool_choice='auto'
)

# 4. 完成任务的输出过程
message = response.choices[0].message
print(f'模型选择工具调用:')
# [ChatCompletionMessageFunctionToolCall(id='call_abf29d9eaecc4c2da66ecc', function=Function(arguments='{"path": "data/note.txt"}', name='read_local_text_file'), type='function', index=0)]
print(message.tool_calls) 

if message.tool_calls:
    tool_call = message.tool_calls[0]
    tool_name = tool_call.function.name
    tool_args = json.loads(tool_call.function.arguments)

    print('模型生成参数: ')
    print(tool_args)
    if tool_name == 'calculator_add':
        tool_result = calculator_add(**tool_args)
    else:
        tool_result = {
            'success': False,
            'error': f'未知工具：{tool_name}'
        }

print('工具执行结果：')
print(tool_result)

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




