import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel , Field
from rich.console import Console

console = Console()

load_dotenv()

class AgentTask(BaseModel):
    task_name:str = Field(description='任务名称')
    user_goal:str = Field(description='用户目标')
    max_steps:int = Field(default=5, description='最大执行步骤')



def demo_hello_agent():
    print("Hello from ai-agent-dev!")
    client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
    )
    response = client.chat.completions.create(
        model = os.getenv('DASHSCOPE_MODEL'),
        messages = [
            {'role': 'system', 'content': '你是一个严谨的AI Agent 开发助手'},
            {'role': 'user', 'content': '用一句话解释什么是AI Agent'},
        ],
        temperature=0.3
    )
    print(response.choices[0].message.content)


def demo_lean_task():
    print("学习计划生成")
    task = AgentTask(
        task_name='学习计划生成',
        user_goal = '生成一份Docker入门学习计划',
        max_steps = 3
    )
    print(task.model_dump()) # > {'task_name': '学习计划生成', 'user_goal': '生成一份Docker入门学习计划', 'max_steps': 3}
     

import chromadb

def demo_easy_rag():
    client = chromadb.PersistentClient(path='./data/chroma')
    collection = client.get_or_create_collection(name = 'book_notes')
    collection.add(
        documents=[
            'AI Agent 由大模型，工具，记忆，规划组成',
            'RAG 可以让大模型基于外部文档回答问题'
        ],
        ids = ['doc1', 'doc2']
    )
    result = collection.query(
        query_texts=['AI Agent 由哪些部分组成?'],
        n_results=2
    )
    print(result['documents'])
    console.print(f"  rag: {result['documents']}")
    console.print("[green]Agent 启动成功[/green]")
    console.print("[yellow]正在调用工具: calculator[/yellow]")
    console.print("[blue]任务执行完成[/blue]")

def main():
    # demo_hello_agent()

    # demo_lean_task()

    demo_easy_rag()

    
    pass



if __name__ == "__main__":
    main()
