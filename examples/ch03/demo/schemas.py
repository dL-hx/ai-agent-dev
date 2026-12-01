# 定义学习计划的数据结构

from pydantic import BaseModel, Field
from typing import List

class DayPlan(BaseModel):
    day:int = Field(description='学习天数')
    topic:str = Field(description='当天学习主题')
    knowledge_tasks:List[str]= Field(description='核心知识点')
    practice_tasks:List[str] = Field(description='练习任务')
    expected_result:str = Field(description='学习完成后预期结果')

class StudyPlan(BaseModel):
    title:str = Field(description='学习计划标题')
    subject: str = Field(description='学习方向')
    level:str = Field(description='学习基础')
    total_days:int = Field(description='总学习天数')
    days: List[DayPlan] = Field(description='每日学习安排')