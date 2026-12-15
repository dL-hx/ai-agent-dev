r"""
cli2 —— 知识库增量写入 / 更新文档验证

$ cd knowledge_agent
$ python -m app.cli2
"""

from app.document_loader import parse_pdf, split_txt
from app.vector_store import (
    save_chunks,
    get_collect_len,
    delete_by_source,
    search_docs,
    delete_collection,
)
from app.embedding import build_embedding


def update_document(pdf_path: str, source: str, chunk_size: int = 80, overlap: int = 20):
    """
    增量更新一篇文档：
    1. 删除该 source 的旧索引（不动其他文档）
    2. 解析 PDF
    3. 切分文本
    4. 写入新索引
    """
    print(f"\n========== 更新文档: {source} ==========")

    # 1. 先删除旧索引，避免旧 chunk 残留
    delete_by_source(source)

    # 2. 解析并切分
    content = parse_pdf(pdf_path)
    print("内容预览:", content[:300])

    chunks = split_txt(content, chunk_size=chunk_size, overlap=overlap)
    print(f"切分 chunk 数量: {len(chunks)}")
    if chunks:
        print("首个 chunk 预览:", chunks[0])

    # 3. 写入新索引
    save_chunks(chunks, source)

    # 4. 查看集合总数
    get_collect_len()


if __name__ == "__main__":
    # delete_collection("knowledge_base")
    # 1. 写入/更新 agent_book.pdf
    
    update_document("./documents/agent_book.pdf", "agent.pdf")

    # 2. 写入/更新新文档 rag.pdf（如果之前有旧 rag.pdf 索引，会先删旧再写新）
    update_document("./documents/rag.pdf", "rag.pdf")

    # 3. 可选：验证检索是否包含两个文档
    query_vector = build_embedding("RAG 为什么能提高回答准确性？")
    hits = search_docs(query_vector, top_k=3)
    print("\n========== 检索验证 ==========")
    for i, hit in enumerate(hits, 1):
        payload = hit.payload or {}
        print(f"[{i}] score={hit.score:.4f} source={payload.get('source')} text={payload.get('text', '')[:80]}")

    # 4. 如果只是演示删除某篇文档，单独放在最后，不要紧跟在 save 后面：
    # delete_by_source("rag.pdf")
    # get_collect_len()