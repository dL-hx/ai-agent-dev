"""第3章 3.4 — 学习计划生成 Agent（结构化 JSON 输出）。练习

Prompt设计, 结构化输出， 上下文管理

从模型调用--> 任务型智能体

输出： 学习计划
自动拆分学习计划， 生成学习主题，知识点，练习任务，强调结构化组织与任务规划能力

“模型输出 → 清洗 → JSON 解析 → Pydantic 校验”这条链路

复杂时候使用LCEL 单向管道写法进行优化

流程变复杂再上 LangGraph
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

from study_plan_prompt import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
# 1. Prompt 模板设计
load_dotenv()

client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

model_name = os.getenv('DASHSCOPE_MODEL')

# 2. 输出格式说明： USER_PROMPT_TEMPLATE 模板接收动态参数

user_prompt = USER_PROMPT_TEMPLATE.format(
subject='Agent学习',
level='有一定python的基础的前端react开发者',
days=15,
hours_per_day=2,
goal='掌握Agent开发基本规范，并能够学会多Agent调用搭建LLMOPS平台',
)

# 观察模型接收到的用户prompt
print('发生给模型的用户Prompt:')
print(user_prompt)

# 3. 模型生成：由大模型进行组织
response = client.chat.completions.create(
    model = model_name,
    messages = [
        {'role': 'system', 'content': SYSTEM_PROMPT},
        {'role': 'user', 'content': user_prompt}
    ],
    temperature = 0.3
)
# 4. 完成任务的输出过程

answer = response.choices[0].message.content
print(f'Agent输出: {answer}')