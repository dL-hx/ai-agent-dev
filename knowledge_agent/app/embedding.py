# 负责文本向量化
import os
from common.llm import get_llm_client


def build_embedding(text: str) -> list[float]:
    """文本向量化，使用千问 text-embedding-v3。"""
    client = get_llm_client()
    model = os.getenv("DASHSCOPE_EMBEDDING_MODEL", "text-embedding-v3")

    response = client.embeddings.create(
        model=model,
        input=text,
    )
    return response.data[0].embedding