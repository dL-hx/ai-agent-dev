"""
时间日期Agent:
用于获取真实系统时间,而不是依赖模型猜测。
模型可以理解 "今天", "当前时间", "三天后"等表述
完成时间查询,日期计算,简单日程类任务
"""

# 创建Agent调用文件


# 定义agent
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from datetime_tool import (
    add_days_schema,
    get_current_datetime_schema,
    add_days,
    get_current_datetime,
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
            {'role': 'system', 'content': '你是一个可以调用时间日期工具的Agent'},
            {'role': 'user', 'content': '今天是几号？三天后是哪一天'}
        ]



# 3.调用大模型,得到得到 tool_result

response = client.chat.completions.create(
    model = model_name,
    messages = messages,
    tools = [get_current_datetime_schema, add_days_schema],
    tool_choice='auto'
)

# 4. 完成任务的输出过程
message = response.choices[0].message
print(f'模型选择工具调用:')
# [ChatCompletionMessageFunctionToolCall(id='call_abf29d9eaecc4c2da66ecc', function=Function(arguments='{"path": "data/note.txt"}', name='read_local_text_file'), type='function', index=0)]
print(message.tool_calls) 
messages.append(message)


for tool_call in message.tool_calls:
    tool_name = tool_call.function.name
    tool_args = json.loads(tool_call.function.arguments)

    print('模型生成参数: ')
    print(tool_args)
    if tool_name == 'get_current_datetime':
        tool_result = get_current_datetime()
    elif tool_name == 'add_days':
        tool_result = add_days(**tool_args)
    else:
        tool_result = {
            'success': False,
            'error': f'未知工具：{tool_name}'
        }

    print('工具名称:')
    print(tool_name)
    print('工具执行结果：')
    print(tool_result)

    

    messages.append({
        'role': 'tool',
        'tool_call_id': tool_call.id,
        'content': json.dumps(tool_result, ensure_ascii=False)
    })



print('输出messages：')
print(messages)
final_response = client.chat.completions.create(
    model = model_name,
    messages = messages
)


# 4. 完成任务的输出过程
answer = final_response.choices[0].message.content

print(f'Agent最终回答')
print(f'{answer}')
