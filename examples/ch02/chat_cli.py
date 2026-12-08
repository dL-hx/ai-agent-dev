"""第2章 2.3.2 — 命令行聊天程序。"""
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

model_name = os.getenv('DASHSCOPE_MODEL')

while True:
    user_input = input('用户: ')
    if user_input.strip() in ['退出', 'exit', 'quit']:
        print('程序已结束')
        break
    response = client.chat.completions.create(
        model = model_name,
        messages = [
            {'role': 'system', 'content': '你是一个专业,清晰耐心的AI助手。'},
            {'role': 'user', 'content': user_input}
        ],
        temperature = 0.3
    )
    answer = response.choices[0].message.content
    print(f'助手: {answer}')