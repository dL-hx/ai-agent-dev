"""
Agent多工具协同 实战-主函数
"""

import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from tools_registry import TOOLS, tool_schemas

load_dotenv()

# 1. 配置模型基本信息
client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

model_name = os.getenv('DASHSCOPE_MODEL')


# 2. 设置系统提示词和用户提示词
messages = [
            {'role': 'system', 'content': '你是一个个人助理Agent'},
            {'role': 'user', 'content': '今天日期是几月几日？顺便计算23+58'},
            {'role': 'user', 'content': '读取 data/note.txt, 并总结它的内容。'},
        ]



# 3.调用大模型,得到得到 tool_result

response = client.chat.completions.create(
    model = model_name,
    messages = messages,
    tools = tool_schemas,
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
    tool_func = TOOLS.get(tool_name)
    tool_result = tool_func(**tool_args) if tool_func else {"success": False, "error": f"未知工具：{tool_name}"}

    print(f'调用工具名称:{tool_name}')
    print(f'工具执行结果：{tool_result}')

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
