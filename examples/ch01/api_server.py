import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI

load_dotenv()

app = FastAPI(title='AI Agent Service')

client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

class ChatRequest(BaseModel):
    message:str


class ChatResponse(BaseModel):
    answer: str


@app.post('/chat', response_model=ChatResponse)
def chat(req: ChatRequest):
    response = client.chat.completions.create(
        model = os.getenv('DASHSCOPE_MODEL'),
        messages = [
            {'role': 'system', 'content': '你是一个AI Agent 开发助手'},
            {'role': 'user', 'content':  req.message},
        ],
        temperature=0.3
    )
    return ChatResponse(answer=response.choices[0].message.content)



       
