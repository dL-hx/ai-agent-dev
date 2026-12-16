r"""
系统主入口

$ cd knowledge_agent
$ python -m app.main


启动服务
$ cd knowledge_agent
$ uvicorn app.main:app --host 0.0.0.0 --port 8000
"""
import os
import uuid
from fastapi import FastAPI, UploadFile, File
from app.embedding import build_embedding
from pydantic import BaseModel
from app.vector_store import search_docs
from common.llm import get_llm_client


UPLOAD_DIR = './documents'

os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI()

@app.post('/upload')
async def upload_file(file:UploadFile=File(...)):
    # 增加文件类型检查
    allowed_type = [
        '.txt',
        '.pdf',
        '.md',
        '.docx'
    ]
    file_ext = os.path.splitext(file.filename)[1]
    if file_ext not in allowed_type:
        return {
            'status': 'error',
            'file_name': '文件类型不支持'
        }
    # 生成唯一的文件名
    unique_name = f"{uuid.uuid4()}{file_ext}"
    # 保存文件
    save_path = os.path.join(UPLOAD_DIR, unique_name)
    with open(save_path, 'wb') as f:
        content = await file.read()
        f.write(content)
    return {
        'status': 'success',
        'file_name': unique_name
    }


class ParseRequest(BaseModel):
    file_name: str          # /upload 返回的唯一文件名
    chunk_size: int = 200   # 与 split_txt 默认值保持一致
    overlap: int = 50


@app.post('/documents/parse')
def parse_document_api(req: ParseRequest):
    """解析已上传的文档并切分（待实现：parse_document → split_txt → save_chunks）"""
    pass


class ChatRequest(BaseModel):
    question:str
    session_id: str



def clean_question(question):
    question = question.strip()
    question = question.replace('\n', '')
    return question

@app.post('/chat')
def chat(req: ChatRequest):
    print('收到用户问题:')
    question = clean_question(req.question)

    # 增加对问题长度的限制
    MAX_QUESTION_LENGTH = 1000
    if not question:
        return {'status': 'error', 'message': '问题不能为空'}
    if len(question) > MAX_QUESTION_LENGTH:
        return {'status': 'error', 'message': '问题长度超出限制'}

    # 1. 向量化 + 检索
    query_vector = build_embedding(question)
    results = search_docs(query_vector, top_k=3)
    print(results)

    # 2. 构造 retrieved_docs
    retrieved_docs = []
    for item in results:
        payload = item.payload or {}
        text = payload.get("text", "").strip()
        if not text:
            continue

        retrieved_docs.append({
            "file_name": payload.get("file_name") or payload.get("source"),
            "chunk_index": payload.get("chunk_index"),
            "text": text,
            "score": item.score,
        })

    print("retrieved_docs =", retrieved_docs)

    # 3. 空判断要反过来
    if len(retrieved_docs) == 0:
        return {
            "status": "success",
            "answer": "知识库中未找到相关内容"
        }

    # 4. 拼带引用的上下文
    context_parts = []
    for i, doc in enumerate(retrieved_docs, start=1):
        context_parts.append(
            f"[引用{i}]\n"
            f"来源文件: {doc['file_name']} | chunk_index: {doc['chunk_index']}\n"
            f"内容: {doc['text']}"
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
请基于以下知识库内容回答问题。

知识库内容：
{context}

用户问题：
{question}

要求：
1. 必须基于知识内容；
2. 回答结束后列出引用来源；
3. 使用中文回答
""".strip()

    # 5. 调用 LLM
    client = get_llm_client()
    response = client.chat.completions.create(
        model=os.getenv('DASHSCOPE_MODEL'),
        messages=[
            {'role': 'system', 'content': '你是知识库回答Agent'},
            {'role': 'user', 'content': prompt},
        ],
        temperature=0.3
    )

    answer = response.choices[0].message.content

    # 6. 构造引用信息
    references = []
    for index, doc in enumerate(retrieved_docs, start=1):
        references.append(
            f"[{index}] {doc['file_name']} Chunk-{doc['chunk_index']}"
        )

    final_answer = answer + '\n\n引用信息:\n' + '\n'.join(references)

    return {
        'status': 'success',
        'answer': final_answer
    }