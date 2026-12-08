"""第2章 2.4.2 — 最小 Agent 程序
具有系统提示词  + 对话历史 + 模型调用 = 命令行智能体

目前缺少：工具调用 ？ 知识库 ？ 任务规划？

已经具备Agent基础运行框架

> **普通聊天机器人是“会说话的智能”,而 AI Agent 是“会做事的智能”——它不只是回答问题,而是真正帮你把事情办成。**

---

如果你想,我可以手把手教你做一个简单的 AI Agent（比如自动查天气+发提醒）,只需要几行代码或几个设置就行 😄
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

system_prompt = """
你是一个AI Agent入门学习助手。
回答要求:
1. 表达清楚, 避免复杂术语堆砌；
2. 优先结合例子解释概念；
3. 回答内容要围绕用户问题展开；
4. 不编造不存在的功能与事实。
"""


messages = [{
    'role': 'system',
    'content': system_prompt
}]

print('最小Agent程序 已启动, 输入"退出"结束程序')

while True:
    user_input = input('\n用户: ').strip()
    if user_input in ['退出', 'exit', 'quit']:
        print('程序已结束')
        break
    if not user_input:
        print('Agent: 请输入有效内容')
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
        print('Agent: ',end='', flush=True)

        # 保存完整回答,多轮对话时候,将片段拼接到上下文,保存到message中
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
        print(f'\nAgent: 模型调用失败, 错误信息: {e}')