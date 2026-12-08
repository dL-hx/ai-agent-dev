"""
第4章  4.2 工具能力封装为HTTP接口, 可以通过JSON 提交方式调用

创建FastAPI 文件


启动服务：
uvicorn tool_api:app --reload --host 127.0.0.1 --port 9002 --app-dir=./examples/ch04


{'a': 23, 'b': 58}

返回结果
{
        'success':True,
        'operation': 'add',
        'a':23,
        'b': 58,
        'result': 81
}
"""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title='Tool Function API')

class AddRequest(BaseModel):
    a: int
    b: int

@app.post('/tools/calculator-add')
def calculator_add_api(req: AddRequest):
    return {
        'success':True,
        'operation': 'add',
        'a': req.a,
        'b': req.b,
        'result': req.a + req.b
    }