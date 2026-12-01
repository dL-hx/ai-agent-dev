import os
import json
from dotenv import load_dotenv
from openai import OpenAI

from schemas import DayPlan, StudyPlan
load_dotenv()

client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

model_name = os.getenv('DASHSCOPE_MODEL')


# 用一个示例对象描述目标结构（避免手写 schema 出错）
schema_str = json.dumps(StudyPlan.model_json_schema(), ensure_ascii=False, indent=2)

system_prompt = f"""
你是一个专业学习计划生成 Agent。

输出要求：
1. 必须返回合法 JSON，不允许输出 JSON 以外的任何解释文字
2. 必须严格遵循下面的 JSON Schema，字段名、层级、类型必须完全一致：

{schema_str}

3. total_days 必须等于 days 数组长度
4. 学习内容必须循序渐进
"""

user_prompt = """
请生成一份 Python入门学习计划。
学习基础： 零基础
学习周期： 3天
每日学习时间： 2小时
学习目标： 掌握Python基础语法, 并能编写简单命令行程序

请严格按照JSON结构输出。
"""

response = client.chat.completions.create(
    model = model_name,
    messages = [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': user_prompt}
    ],
    temperature = 0.3
)


# 4. 完成任务的输出过程

answer = response.choices[0].message.content
print(f'Agent输出: {answer}')

try:
    parsed_json = json.loads(answer)
    study_plan = StudyPlan(**parsed_json)
    print('\n结构化解析成功')
    print(study_plan.title)
    print(study_plan.days[0].topic)
    for d in study_plan.days:
        print(f'- {d.topic}')

    # 结构化保存数据结果
    with open('output/study_plan.json', 'w', encoding='utf-8') as f:
        json.dump(parsed_json, f, ensure_ascii=False, indent=2)
    print(f'学习计划已保存到 output/study_plan.json')
except json.JSONDecodeError as e:
    print(f'原始返回内容 >>> {repr(answer)}')
    print(f'JSON解析失败: {e}')
except Exception as e:
    # 便于排查：把原始 JSON 也打印出来
    print(f'Pydantic 校验失败: {e}')
    # print(f'原始 JSON >>> {json.dumps(parsed_json, ensure_ascii=False, indent=2)}')