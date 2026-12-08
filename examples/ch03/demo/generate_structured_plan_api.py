"""第3章 3.6 — 学习计划生成 Agent http接口化
$ uvicorn generate_structured_plan_api:app --reload --host 127.0.0.1 --port 9002 --app-dir=./examples/ch03/demo

{
  "subject": "从零开发ai agent",
  "level": "有一定python的基础的前端react开发者",
  "days": 7,
  "hours_per_day": 2,
  "goal": "agent 初中级开发者水平"
}

"""
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from pathlib import Path
import uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from schemas import StudyPlan          # ★ 只从 schemas 引入,不再本地重定义

load_dotenv()

OUTPUT_DIR = Path('output')
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title='Study Plan Agent API')

client = OpenAI(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url=os.getenv('DASHSCOPE_BASE_URL'),
)
model_name = os.getenv('DASHSCOPE_MODEL')

# 从 Pydantic 模型自动生成 schema,杜绝手写漂移
schema_str = json.dumps(StudyPlan.model_json_schema(), ensure_ascii=False, indent=2)

system_prompt = f"""
你是一个专业学习计划生成 Agent。

输出要求：
1. 必须返回合法 JSON,不允许输出 JSON 以外的任何解释文字
2. 必须严格遵循下面的 JSON Schema,字段名、层级、类型必须完全一致：

{schema_str}

3. total_days 必须等于 days 数组长度
4. 学习内容必须循序渐进
"""


class StudyPlanRequest(BaseModel):
    subject: str
    level: str
    days: int
    hours_per_day: float
    goal: str


@app.post('/generate-plan', response_model=StudyPlan)
def generate_plan(req: StudyPlanRequest):
    # ★ 用 f-string 把请求参数填进去,这才是本次请求该做的事
    user_prompt = (
        f"请生成一份 {req.subject} 学习计划。\n"
        f"学习基础：{req.level}\n"
        f"学习周期：{req.days} 天\n"
        f"每日学习时间：{req.hours_per_day} 小时\n"
        f"学习目标：{req.goal}\n\n"
        f"请严格按照上述 JSON Schema 输出。"
    )

    response = client.chat.completions.create(
            model=model_name,
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ],
            temperature=0.3,
        )
    answer = response.choices[0].message.content

    try:
        parsed_json = json.loads(answer)
        study_plan = StudyPlan(**parsed_json)
        # 结构化保存数据结果
          # ★ 用 UUID 生成唯一文件名,永不覆盖
        plan_id = uuid.uuid4().hex
        file_path = OUTPUT_DIR / f'study_plan_{plan_id}.json'

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(parsed_json, f, ensure_ascii=False, indent=2)
        print(f'学习计划已保存到 {file_path}')
    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f'JSON 校验失败: {e}; raw={json.dumps(parsed_json, ensure_ascii=False)}',
        )

    return study_plan       # response_model 会自动 dump,不用手动 model_dump()