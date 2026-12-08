"""
个人助手agent封装为api服务基座代码
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
# 把刚才写好的 run_agent 导入进来
from en_multi_tool_agent import run_agent 

app = FastAPI(title="个人助理 Agent API")

# 1. 定义前端传过来的数据格式
class ChatRequest(BaseModel):
    message: str                 # 用户当前发的问题
    history: list[dict] = []     # 历史对话记录 (前端传，或后端存)

# 2. 定义一个 POST 接口
@app.post("/chat")
def chat_api(req: ChatRequest):
    # 组装 messages
    messages = [{"role": "system", "content": "你是一个个人助理Agent"}]
    messages.extend(req.history)
    messages.append({"role": "user", "content": req.message})
    
    try:
        # 调用你写的核心循环
        final_answer, full_messages = run_agent(messages)
        
        # 返回给前端
        return {
            "code": 200,
            "answer": final_answer,
            # 把这轮完整的对话历史返回去，前端下次请求可以带上
            "messages": full_messages 
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 启动命令：uvicorn api_server:app --reload