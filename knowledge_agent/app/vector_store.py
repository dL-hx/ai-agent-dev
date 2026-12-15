# 负责向量数据库操作： 负责连接 Qdrant、写入向量、检索向量。
import os
import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import (
    VectorParams,
    Distance,
    PointStruct,
    FilterSelector,
    Filter,
    FieldCondition,
    MatchValue,
)

from app.embedding import build_embedding

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "personal_knowledge")
VECTOR_SIZE = 1024

qdrant = QdrantClient(url=QDRANT_URL)

# 只在集合不存在时创建，避免每次导入模块都清空已有索引
if not qdrant.collection_exists(COLLECTION_NAME):
    qdrant.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=VECTOR_SIZE,
            distance=Distance.COSINE,
        ),
    )


# 将切分后的 chunk 写入索引
def save_chunks(chunks, file_name):
    if not chunks:
        print("没有可写入的 chunk")
        return

    points = []
    for index, chunk in enumerate(chunks):
        vector = build_embedding(chunk)

        # 同一个文件、同一个 chunk_index 重复写入会覆盖，不会产生重复数据
        point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{file_name}:{index}"))

        points.append(
            PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "doc_id": file_name,
                    "source": file_name,
                    "file_name": file_name,
                    "chunk_index": index,
                    "text": chunk,
                },
            )
        )

    qdrant.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True,
    )
    print(f"知识片段写入完成: {len(points)} 条")


# 单条向量写入
def save_vector(doc_id: str, text: str, vector: list[float]):
    # 与 save_chunks 使用同样的 ID 规则，chunk_index 固定为 0
    point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{doc_id}:0"))

    qdrant.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "doc_id": doc_id,
                    "source": doc_id,
                    "file_name": doc_id,
                    "chunk_index": 0,
                    "text": text,
                },
            )
        ],
        wait=True,
    )
    print(f"单条向量写入完成: {doc_id}")



# 删除整个 collection（集合和所有数据一起删）
def delete_collection(collection_name: str = COLLECTION_NAME) -> None:
    if qdrant.collection_exists(collection_name):
        qdrant.delete_collection(collection_name=collection_name)
        print(f"集合已删除: {collection_name}")
    else:
        print(f"集合不存在，无需删除: {collection_name}")
# 删除整个集合
# delete_collection("knowledge_base")


# 删除旧索引
def delete_by_source(value: str, key: str = "source") -> None:
    """
    按 payload 字段删除某个文档的旧索引。
    默认按 source 删除：
        delete_by_source('agent.pdf')
        delete_by_source('doc_001')
    也支持按其他字段删除：
        delete_by_source('doc_001', key='doc_id')
    """
    if not qdrant.collection_exists(COLLECTION_NAME):
        print("旧文档索引已删除")
        return

    qdrant.delete(
        collection_name=COLLECTION_NAME,
        points_selector=FilterSelector(
            filter=Filter(
                must=[
                    FieldCondition(
                        key=key,
                        match=MatchValue(value=value),
                    )
                ]
            )
        ),
        wait=True,
    )
    print("旧文档索引已删除")


# 查看集合条数
def get_collect_len():
    info = qdrant.get_collection(collection_name=COLLECTION_NAME)
    print(f"知识片段共 {info.points_count} 条")
    return info.points_count


# 向量检索
def search_docs(query_vector: list[float], top_k: int = 3):
    if not qdrant.collection_exists(COLLECTION_NAME):
        return []

    results = qdrant.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,
        with_payload=True,
    )
    return results.points