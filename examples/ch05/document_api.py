"""
文档解析能力通过接口调用

$ uvicorn document_api:app --reload --host 127.0.0.1 --port 9002 --app-dir=./examples/ch05
入参：
{
    "path": "data/agent_notes.txt",
    "chunk_size":50,
    "overlap": 10
}

出参结果：
{
    "success": true,
    "total_chunks": 3,
    "chunks": [
        {
            "chunk_id": "chunk_1",
            "source": "data/agent_notes.txt",
            "content": "AI Agent 是一种能够理解任务目标， 调用工具并完成任务的软件系统。\nRAG可以让大模型在回答"
        },
        {
            "chunk_id": "chunk_2",
            "source": "data/agent_notes.txt",
            "content": "G可以让大模型在回答问题前先检索外部知识库。\n文本切分能够把长文本拆成多个较短的片段，便于后续向量化"
        },
        {
            "chunk_id": "chunk_3",
            "source": "data/agent_notes.txt",
            "content": "片段，便于后续向量化和检索。"
        }
    ]
}
"""

from fastapi import FastAPI
from pydantic import BaseModel
from document_parser import parse_txt, split_txt, parse_pdf

app = FastAPI(title='Parse Text or PDF API')

class ParseRequest(BaseModel):
    path: str
    chunk_size: int = 80
    overlap:int = 20

@app.post('/documents/parse')
def parse_document(req: ParseRequest):
    text = parse_txt(req.path)
    chunks = split_txt(text, chunk_size=req.chunk_size, overlap=req.overlap)
    chunk_records = []
    for index, chunk in enumerate(chunks, start=1):
        chunk_records.append({
            'chunk_id': f"chunk_{index}",
            'source': 'data/agent_notes.txt',
            'content': chunk
        })
    return {
        'success': True,
        'total_chunks': len(chunk_records),
        'chunks': chunk_records
    }





# ---------- PDF 解析 ----------
@app.post('/documents/parse-pdf')
def parse_pdf_document(req: ParseRequest):
    # 1. 解析 PDF 文件
    text = parse_pdf(req.path)

    # 2. 业务校验：防空拦截
    if not text.strip():
        raise ValueError("PDF中未提取到文本，可能是扫描件/图片型PDF，需要OCR识别")

    # 3. 切分
    chunks = split_txt(text, chunk_size=req.chunk_size, overlap=req.overlap)

    # 4. 组装结果
    chunk_records = [
        {"chunk_id": f"chunk_{index}", "source": req.path, "content": chunk}
        for index, chunk in enumerate(chunks, start=1)
    ]

    # 只要代码能走到这里，就说明一切都是 200 OK
    return {
        'success': True,
        'total_chunks': len(chunk_records),
        'chunks': chunk_records
    }