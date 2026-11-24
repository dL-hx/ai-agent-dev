"""第3章 3.3 — 结构化输出 Pydantic 模型。"""

from pydantic import BaseModel, Field


class DayPlan(BaseModel):
    day: int = Field(description="第几天")
    topic: str = Field(description="学习主题")
    knowledge_points: list[str] = Field(default_factory=list)
    practice_tasks: list[str] = Field(default_factory=list)
    expected_result: str = Field(description="预期成果")


class StudyPlan(BaseModel):
    title: str
    subject: str
    level: str
    total_days: int
    days: list[DayPlan]


if __name__ == "__main__":
    plan = StudyPlan(
        title="Python 三天入门学习计划",
        subject="Python 编程",
        level="零基础",
        total_days=3,
        days=[
            DayPlan(
                day=1,
                topic="Python 基础语法",
                knowledge_points=["变量", "数据类型", "输入输出"],
                practice_tasks=["完成变量定义练习", "编写输入输出程序"],
                expected_result="能够理解并使用基本语法",
            ),
        ],
    )
    print(plan.model_dump_json(indent=2))
