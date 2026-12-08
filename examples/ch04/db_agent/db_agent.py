r"""
db_agent 让Agent访问结构化数据

 python .\examples\ch04\db_agent\db_agent.py

 
 本质建立在数据查询的机制之上。
 你把 print 换成了 SSE 帧流式输出；即可包装为一个agent接口服务,给前端使用

 ----

 模型选择工具调用:
[ChatCompletionMessageFunctionToolCall(id='call_e471023dcd5f422fa51f8e', function=Function(arguments='{"name": "张三"}', name='query_user'), type='function', index=0)]
模型生成参数: 
{'name': '张三'}
工具执行结果：
{'success': True, 'name': '张三', 'role': '开发工程师'}
Agent最终回答
张三的职位是开发工程师。
"""

# 定义agent
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from db_tool import (
    query_user,
    query_user_schema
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
            {'role': 'user', 'content': '查询下数据库中张三的职位'}
        ]



# 3.调用大模型,得到得到 tool_result

response = client.chat.completions.create(
    model = model_name,
    messages = messages,
    tools = [query_user_schema],
    tool_choice='auto'
)

# 4. 完成任务的输出过程
message = response.choices[0].message
print(f'模型选择工具调用:')
# [ChatCompletionMessageFunctionToolCall(id='call_e471023dcd5f422fa51f8e', function=Function(arguments='{"name": "张三"}', name='query_user'), type='function', index=0)]
print(message.tool_calls) 

if message.tool_calls:
    tool_call = message.tool_calls[0]
    tool_name = tool_call.function.name
    tool_args = json.loads(tool_call.function.arguments)

    print('模型生成参数: ')
    print(tool_args)
    if tool_name == 'query_user':
        tool_result = query_user(**tool_args)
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
    # temperature = 0.3
)


# 4. 完成任务的输出过程
answer = final_response.choices[0].message.content

print(f'Agent最终回答')
print(f'{answer}')




