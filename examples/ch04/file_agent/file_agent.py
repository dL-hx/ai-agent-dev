"""
文件读取Agent:

访问本地文件内容


模型选择工具调用:
[ChatCompletionMessageFunctionToolCall(id='call_8b5500e7051b450d9919fb', function=Function(arguments='{"path": "data/note.txt"}', name='read_local_text_file'), type='function', index=0)]
模型生成参数: 
{'path': 'data/note.txt'}
工具执行结果：
{'success': True, 'path': 'data/note.txt', 'content': 'AI Agent 可以通过工具调用读取文件, 查询数据和执行任务'}
Agent最终回答
文件 `data/note.txt` 的内容为：

**AI Agent 可以通过工具调用读取文件,查询数据和执行任务**

总结：
该文件简要说明了 AI Agent 的功能,即能够通过调用工具来读取本地文件、查询数据,并完成特定任务,体现了其在自动化处理和信息获取方面的应用能力。
"""

# 定义agent
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from file_tool import (
    read_file_tool_schema,
    read_local_text_file,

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
            {'role': 'system', 'content': '你是一个可以读取本地文件的Agent'},
            {'role': 'user', 'content': '读取data/note.txt并总结内容'}
        ]



# 3.调用大模型,得到得到 tool_result

response = client.chat.completions.create(
    model = model_name,
    messages = messages,
    tools = [read_file_tool_schema],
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
    if tool_name == 'read_local_text_file':
        tool_result = read_local_text_file(**tool_args)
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
)


# 4. 完成任务的输出过程
answer = final_response.choices[0].message.content

print(f'Agent最终回答')
print(f'{answer}')




