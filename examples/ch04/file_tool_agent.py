"""
第4章  4.4 文件读取工具接入大模型调用 Agent

Function Calling：

传 Schema（Tools）

收意图（Tool Calls）

本地执行（Function Call）

回传结果（Role: Tool）

"""

import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

model_name = os.getenv('DASHSCOPE_MODEL')


def read_local_text_file(path: str) -> dict:
    """
    读取本地文本文件内容
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        return {
            "success": True,
            "path": path,
            "content": content
        }
    except FileNotFoundError:
        return  {
            "success": False,
            "path": path,
            "error": '文件不存在'
        }
    except Exception as e:
        return  {
            "success": False,
            "path": path,
            "error": str(e)
        }




# 工具的schema定义
read_file_tool_schema = {
    'type': 'function',
    'function': {
        'name': 'read_local_text_file',
        'description': '读取本地UTF-8编码的文本文件内容,适合于用户要求查看,总结或分析某个TXT文件的场景',
        'parameters': {
            'type': 'object',
            'properties': {
                'path': {
                    'type': 'string',
                    'description': '需要读取的本地文本文件路径,例如data/note.txt'
                },
            },
            'required': ['path']
        }
    }
}



messages = [
            {'role': 'system', 'content': '你是一个可以读取本地文本文件并总结内容的Agent'},
            {'role': 'user', 'content': '读取data/note.txt,并用一句话总结它的内容'}
        ]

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

    if tool_name == 'read_local_text_file':
        tool_result = read_local_text_file(**tool_args)
    else:
        tool_result = {
            'success': False,
            'error': f'未知工具：{tool_name}'
        }


# print('工具执行结果：')
# print(tool_result)
# # {'success': True, 'path': 'data/note.txt', 'content': 'AI Agent 可以通过工具调用读取文件, 查询数据和执行任务'}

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
# AI Agent 可以通过工具调用读取文件、查询数据和执行任务。




