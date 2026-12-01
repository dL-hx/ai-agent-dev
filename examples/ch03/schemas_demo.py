"""第3章 3.3 — 结构化输出 Pydantic 模型 练习。

单智能体的基本结构：
输入，模型，输出 三段式结构


"""

# 定义学习计划中的单日安排
from pydantic import BaseModel, Field
from typing import List
import json

class DayPlan(BaseModel):
    day:int = Field(description='学习天数编号')
    topic: str = Field(description='当天学习主题')
    tasks: List[str] = Field(description='当天学习任务列表')
    

class StudyPlan(BaseModel):
    title:str = Field(description='学习计划标题')
    target_user: str = Field(description='适用学习对象')
    days: List[DayPlan] = Field(description='每日学习安排')

json_text = """
{
  "title": "Python 三天入门学习计划",
  "target_user": "Python 编程",
  "days": [
    {
      "day": 1,
      "topic": "Python 基础语法",
      "tasks": [
        "变量",
        "数据类型",
        "输入输出"
      ]
    }
  ]
}
"""



wrong_data = {
  "title": "Python 三天入门学习计划",
  "target_user": "Python 编程",
  "days": [
    {
      "day": '第一天',
      "topic": "Python 基础语法",
      "tasks": [
        "变量",
        "数据类型",
        "输入输出"
      ]
    }
  ]
}


try:
    data = json.loads(json_text)
    plan = StudyPlan(**data)
    print(plan.title)
    print(plan.days[0].topic)
except json.JSONDecodeError as e:
    print(f'JSON解析失败: {e}')


try:
    plan = StudyPlan(**wrong_data)
    print(plan.title)
    print(plan.days[0].topic)
except json.JSONDecodeError as e:
    print(f'JSON解析失败: {e}')