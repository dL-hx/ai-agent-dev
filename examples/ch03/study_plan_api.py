"""第3章 3.4 — 学习计划生成 Agent http接口化
启动服务
postman提交请求
查看response返回结果

基本闭环： 用户请求--->结构化结果返回 

$ uvicorn study_plan_api:app --reload --host 127.0.0.1 --port 9002 --app-dir=./examples/ch03
"""
import os
import json
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI

from study_plan_prompt import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

load_dotenv()
app = FastAPI(title='Study Plan Agent API')

client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

model_name = os.getenv('DASHSCOPE_MODEL')

# 请求参数
class StudyPlanRequest(BaseModel):
    subject:str
    level:str
    days:int
    hours_per_day:float
    goal:str


class StudyPlanResponse(BaseModel):
    result: str


@app.post('/study-plan')
def chat(req: StudyPlanRequest):
    user_prompt =  USER_PROMPT_TEMPLATE.format(
        subject=req.subject,
        level=req.level,
        days=req.days,
        hours_per_day=req.hours_per_day,
        goal=req.goal,
    )
    print(f'{user_prompt}')
    print(f'{SYSTEM_PROMPT}')
    response = client.chat.completions.create(
        model = model_name,
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': user_prompt},
        ],
        temperature=0.2,
    )
     
    answer = response.choices[0].message.content
    try:
        answer = answer.strip()
        if answer.startswith("```"):
            answer = answer.split("\n", 1)[1]
            answer = answer.rsplit("```", 1)[0]
            answer = answer.strip()
        parsed = json.loads(answer)
        return {'result': parsed}
    except json.JSONDecodeError as e:
        print(f'JSON解析失败: {e}')
        print(f'原始返回内容 >>> {repr(answer)}')   # repr 能看到 \n 和 ``` 等
        return {
             'result': answer,
             'warning': "模型返回内容不是合法的JSON",
        }


