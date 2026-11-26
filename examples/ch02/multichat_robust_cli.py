"""第2章 2.3.4 — 多轮对话，命令行聊天程序-增加基础异常处理与输入控制


异常处理？

处理空输入， 接口异常与配置缺失等情况

- 循环中加入输入检查， 对模型的调用过程进行异常捕获
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv('DASHSCOPE_API_KEY')
base_url = os.getenv('DASHSCOPE_BASE_URL')
model_name = os.getenv('DASHSCOPE_MODEL')

if not api_key:
    raise ValueError('未检测到 api_key, 请检查.env文件配置')

client = OpenAI(
        api_key = api_key,
        base_url = base_url,
)

messages = [{
    'role': 'system',
    'content': '你是一个专业， 清晰耐心的AI助手' 
}]

print('命令行聊天程序已启动，输入"退出"结束程序。')

while True:
    user_input = input('用户: ').strip()
    if user_input in ['退出', 'exit', 'quit']:
        print('程序已结束')
        break
    if not user_input:
        print('助手： 请输入有效内容')
        continue
    messages.append({
        'role': 'user',
        'content': user_input
    })
    try:
        response = client.chat.completions.create(
        model = model_name,
        messages = messages,
        temperature = 0.3
         )
        answer = response.choices[0].message.content
        messages.append({
            'role': 'assistant',
            'content': answer
        })

        print(f'助手：{answer}')
    except Exception as e:
        print(f'助手：模型调用失败，错误信息：{e}')



        


