"""第2章 2.3.5 — 实现流式输出聊天程序。

让模型 打字机效果显示，   而不是等待完整结果一次返回。

作用： 回答较长，任务处理复杂场景，让用户更快看到系统响应

普通模型调用： 需要服务端将完整内容生成后 一次性返回， 程序只有等到全部生成结束之后，才能拿到最终结果。
流式输出： 会把生成内容拆分多个小片段， 一边接收，一边打印到终端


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
    'content': '你是一个专业，清晰，耐心的AI助手'
}]

print('命令行流式聊天程序已启动， 输入"退出"结束程序')

while True:
    user_input = input('\n用户: ').strip()
    if user_input in ['退出', 'exit', 'quit']:
        print('程序已结束')
        break
    if not user_input:
        print('助手: 请输入有效内容')
        continue

    messages.append({
        'role': 'user',
        'content': user_input
    })

    try:
        stream = client.chat.completions.create(
            model=model_name,
            messages = messages,
            temperature=0.3,
            stream=True
        )
        print('助手: ',end='', flush=True)

        # 保存完整回答，多轮对话时候，将片段拼接到上下文，保存到message中
        full_answer = ''
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                print(delta, end='', flush=True)
                full_answer += delta
        print()
        messages.append({
                    'role': 'assistant',
                    'content': full_answer
        })
    except Exception as e:
        print(f'\n助手: 模型调用失败, 错误信息: {e}')