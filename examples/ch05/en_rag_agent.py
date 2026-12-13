"""第5章 5.3 — PDF/文档问答 RAG Agent（本地 Chroma + 引用来源）。 工程写法"""

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import chromadb
from chromadb.api.types import Documents, Embeddings

from ch05.document_parser import parse_txt, split_text
from common.llm import chat

_EMBED_DIM = 384


class LocalDemoEmbedding:
    """离线确定性嵌入，无需下载外部模型。"""

    @staticmethod
    def name() -> str:
        return "local_demo_hash"

    def embed_query(self, input: Documents) -> Embeddings:
        return self.__call__(input)

    def __call__(self, input: Documents) -> Embeddings:
        out: Embeddings = []
        for text in input:
            digest = hashlib.sha256(text.encode("utf-8")).digest()
            buf = (digest * ((_EMBED_DIM // len(digest)) + 1))[:_EMBED_DIM]
            out.append([float(b) / 255.0 for b in buf])
        return out


def build_knowledge_base(doc_path: str, collection_name: str = "rag_demo") -> chromadb.Collection:
    root = Path(__file__).resolve().parents[2]
    chroma_path = root / "data" / "chroma_rag"
    client = chromadb.PersistentClient(path=str(chroma_path))
    collection = client.get_or_create_collection(
        name=collection_name,
        embedding_function=LocalDemoEmbedding(),
    )

    text = parse_txt(doc_path)
    chunks = split_text(text, chunk_size=60, overlap=15)
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"source": doc_path, "chunk_id": cid} for cid in ids]

    # 重建索引
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass
    collection = client.get_or_create_collection(
        name=collection_name,
        embedding_function=LocalDemoEmbedding(),
    )
    collection.add(documents=chunks, ids=ids, metadatas=metadatas)
    return collection


def rag_answer(collection: chromadb.Collection, question: str, top_k: int = 2) -> dict:
    result = collection.query(query_texts=[question], n_results=top_k)
    docs = result["documents"][0]
    metas = result["metadatas"][0]

    if not docs:
        return {"answer": "知识库中未找到相关内容", "sources": []}

    context = "\n\n".join(f"[{i+1}] {d}" for i, d in enumerate(docs))
    prompt = f"""请基于以下资料回答问题。若资料不足请说明。
在回答末尾列出引用编号。

资料：
{context}

问题：{question}"""

    answer = chat([{"role": "user", "content": prompt}], temperature=0.2)
    sources = [{"chunk_id": m.get("chunk_id"), "source": m.get("source")} for m in metas]
    return {"answer": answer, "sources": sources}


def main():
    doc = Path("data/agent_notes.txt")
    doc.parent.mkdir(exist_ok=True)
    if not doc.exists():
        doc.write_text(
            "AI Agent 由大模型、工具、记忆和规划组成。\n"
            "RAG 可以让大模型基于外部文档回答问题。\n"
            "向量检索能够根据语义相似度查找相关文本。",
            encoding="utf-8",
        )

    collection = build_knowledge_base(str(doc))
    question = "AI Agent 由哪些部分组成？"
    print(f"问题: {question}\n")
    result = rag_answer(collection, question)
    print(f"回答:\n{result['answer']}\n")
    print(f"引用来源: {result['sources']}")


if __name__ == "__main__":
    main()
