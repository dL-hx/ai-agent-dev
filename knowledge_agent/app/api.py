"""
Knowledge Agent FastAPI 接口骨架
说明：
- 所有接口先用 pass 占位，便于后续逐步实现
- 按业务分为：知识库、文档、解析切分/分片、命中测试、问答、Meta/系统
- 建议后续拆分为 app/routers/kb.py、documents.py、chunks.py、chat.py 等
"""

import os
import uuid
from typing import Optional, List

from fastapi import FastAPI, UploadFile, File, Query, Path, Body
from pydantic import BaseModel

app = FastAPI(title="Knowledge Agent API")

UPLOAD_DIR = "./documents"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# =========================================================
# 请求/响应模型
# =========================================================

class KnowledgeBaseCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    embedding_model: Optional[str] = "text-embedding-v3"
    rerank_model: Optional[str] = None
    similarity_threshold: Optional[float] = 0.2
    vector_store_type: Optional[str] = "qdrant"
    enable_multi_turn_rewrite: Optional[bool] = True


class KnowledgeBaseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    embedding_model: Optional[str] = None
    rerank_model: Optional[str] = None
    similarity_threshold: Optional[float] = None
    enable_multi_turn_rewrite: Optional[bool] = None


class ParseConfig(BaseModel):
    chunk_size: int = 200
    overlap: int = 50
    split_mode: str = "fixed"          # fixed / sliding / smart
    metadata_extract: bool = False


class ChunkUpdateRequest(BaseModel):
    text: str
    enabled: Optional[bool] = None


class ChunkEnabledRequest(BaseModel):
    enabled: bool


class ChunkCreateRequest(BaseModel):
    text: str


class SearchTestRequest(BaseModel):
    question: str
    top_k: int = 3


class ChatRequest(BaseModel):
    question: str
    session_id: Optional[str] = None
    kb_id: Optional[str] = None
    top_k: int = 3


class MetadataUpdateRequest(BaseModel):
    metadata: dict


# =========================================================
# 1. 知识库管理
# =========================================================

@app.post("/knowledge-bases")
def create_knowledge_base(req: KnowledgeBaseCreate):
    """创建知识库"""
    pass


@app.get("/knowledge-bases")
def list_knowledge_bases():
    """知识库列表"""
    pass


@app.get("/knowledge-bases/{kb_id}")
def get_knowledge_base(kb_id: str = Path(...)):
    """知识库详情"""
    pass


@app.put("/knowledge-bases/{kb_id}")
def update_knowledge_base(kb_id: str = Path(...), req: KnowledgeBaseUpdate = Body(...)):
    """编辑知识库配置"""
    pass


@app.delete("/knowledge-bases/{kb_id}")
def delete_knowledge_base(kb_id: str = Path(...)):
    """删除知识库"""
    pass


# =========================================================
# 2. 文档上传与管理
# =========================================================

@app.post("/knowledge-bases/{kb_id}/documents/upload")
async def upload_document(
    kb_id: str = Path(...),
    file: UploadFile = File(...),
):
    """上传文档到指定知识库，只保存文件并返回 doc_id / 状态"""
    pass


@app.get("/knowledge-bases/{kb_id}/documents")
def list_documents(
    kb_id: str = Path(...),
    keyword: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
):
    """文档列表：名称、格式、大小、状态、来源、导入时间"""
    pass


@app.get("/documents/{doc_id}")
def get_document(doc_id: str = Path(...)):
    """文档详情"""
    pass


@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str = Path(...)):
    """删除文档及其向量索引"""
    pass


@app.post("/documents/{doc_id}/reparse")
def reparse_document(doc_id: str = Path(...), req: ParseConfig = Body(...)):
    """重新解析/重新切分文档"""
    pass


# =========================================================
# 3. 数据处理 / 分片管理
# =========================================================

@app.post("/documents/{doc_id}/parse")
def parse_document_api(doc_id: str = Path(...), req: ParseConfig = Body(...)):
    """解析文档并生成分片预览（不写入向量库）"""
    pass


@app.post("/documents/{doc_id}/recut")
def recut_document(doc_id: str = Path(...), req: ParseConfig = Body(...)):
    """按新参数重新切分，生成新的分片预览"""
    pass


@app.get("/documents/{doc_id}/chunks")
def list_chunks(
    doc_id: str = Path(...),
    keyword: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """分片列表（切片00、切片01…）"""
    pass


@app.get("/documents/{doc_id}/chunks/{chunk_id}")
def get_chunk(doc_id: str = Path(...), chunk_id: str = Path(...)):
    """查看单个分片内容"""
    pass


@app.put("/documents/{doc_id}/chunks/{chunk_id}")
def update_chunk(
    doc_id: str = Path(...),
    chunk_id: str = Path(...),
    req: ChunkUpdateRequest = Body(...),
):
    """编辑分片内容，可选启用状态"""
    pass


@app.patch("/documents/{doc_id}/chunks/{chunk_id}/enabled")
def set_chunk_enabled(
    doc_id: str = Path(...),
    chunk_id: str = Path(...),
    req: ChunkEnabledRequest = Body(...),
):
    """启用/停用单个分片"""
    pass


@app.delete("/documents/{doc_id}/chunks/{chunk_id}")
def delete_chunk(doc_id: str = Path(...), chunk_id: str = Path(...)):
    """删除单个分片"""
    pass


@app.post("/documents/{doc_id}/chunks")
def create_chunk(doc_id: str = Path(...), req: ChunkCreateRequest = Body(...)):
    """手动新增分片"""
    pass


@app.post("/documents/{doc_id}/chunks/confirm")
def confirm_chunks(doc_id: str = Path(...)):
    """确认分片并正式向量化入库"""
    pass


# =========================================================
# 4. 命中测试 / 检索
# =========================================================

@app.post("/knowledge-bases/{kb_id}/search-test")
def search_test(kb_id: str = Path(...), req: SearchTestRequest = Body(...)):
    """知识库命中测试：返回 top_k 分片、来源、分数"""
    pass


# =========================================================
# 5. RAG 问答与会话
# =========================================================

@app.post("/chat")
def chat(req: ChatRequest):
    """RAG 问答：检索 + 拼 Prompt + 调 LLM，返回 answer 与 sources"""
    pass


# @app.post("/chat/stream")
# def chat_stream(req: ChatRequest):
#     """流式 RAG 问答（SSE/Stream）"""
#     pass


# @app.get("/chat/sessions")
# def list_chat_sessions():
#     """会话列表"""
#     pass


# @app.get("/chat/sessions/{session_id}/messages")
# def list_chat_messages(session_id: str = Path(...)):
#     """会话历史消息"""
#     pass


# @app.delete("/chat/sessions/{session_id}")
# def delete_chat_session(session_id: str = Path(...)):
#     """删除会话"""
#     pass


# =========================================================
# 6. Meta / 标签 / 系统
# =========================================================

@app.get("/documents/{doc_id}/metadata")
def get_document_metadata(doc_id: str = Path(...)):
    """查看文档 Meta 信息"""
    pass


@app.put("/documents/{doc_id}/metadata")
def update_document_metadata(
    doc_id: str = Path(...),
    req: MetadataUpdateRequest = Body(...),
):
    """编辑文档 Meta 信息"""
    pass


@app.post("/documents/{doc_id}/metadata/extract")
def extract_document_metadata(doc_id: str = Path(...)):
    """触发元数据抽取"""
    pass


@app.get("/health")
def health():
    """健康检查"""
    pass