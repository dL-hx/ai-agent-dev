# 负责rag问答流程： ：问题向量化 → 检索 → 拼 Prompt → 调 LLM。
import os
from common.llm import get_llm_client
from app.embedding import build_embedding
from app.vector_store import search_docs


def ask_agent(question: str, top_k: int = 3) -> str:
    """
    RAG 问答：
    1. 用户问题转向量
    2. Qdrant 检索相关片段（ScoredPoint 列表）
    3. 提取 file_name / chunk_index / text / score
    4. 拼带 [引用N] 的上下文
    5. 调 LLM 生成回答并附加引用信息
    """

    # 1. 问题向量化（必须与写入时使用同一个 embedding 模型）
    query_vector = build_embedding(question)

    # 2. 检索知识库，返回 list[ScoredPoint]
    results = search_docs(query_vector, top_k=top_k)

    # 3. 提取检索结果，统一成 retrieved_docs
    retrieved_docs = []
    for item in results:
        payload = item.payload or {}
        text = payload.get("text", "").strip()
        if not text:
            continue

        retrieved_docs.append({
            "file_name": payload.get("file_name") or payload.get("source") or "未知来源",
            "chunk_index": payload.get("chunk_index"),
            "text": text,
            "score": getattr(item, "score", None),
        })

    if not retrieved_docs:
        return "知识库中未找到相关内容"

    # 4. 拼带引用编号的上下文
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
1. 必须基于知识库内容回答，不要编造；
2. 回答中标注依据的引用编号，例如 [引用1]；
3. 回答结束后列出引用来源；
4. 使用中文回答。
""".strip()

    # 5. 调用大模型
    client = get_llm_client()
    model_name = os.getenv("DASHSCOPE_MODEL", "qwen-plus")

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": "你是知识库回答 Agent"},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
    )

    answer = response.choices[0].message.content

    # 6. 拼接引用信息
    references = []
    for index, doc in enumerate(retrieved_docs, start=1):
        references.append(
            f"[{index}] {doc['file_name']} Chunk-{doc['chunk_index']}"
        )

    final_answer = answer + "\n\n引用信息:\n" + "\n".join(references)
    return final_answer