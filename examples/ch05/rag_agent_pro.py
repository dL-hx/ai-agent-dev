"""
rag 进阶版本实现
"""

import os
import sys
import logging
from pathlib import Path
from typing import List, Dict, Any

import chromadb
from chromadb.api.types import Documents, Embeddings
from sentence_transformers import SentenceTransformer
from openai import OpenAI
from dotenv import load_dotenv

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ==========================================
# 1. 封装真实的 BGE Embedding 模型
# ==========================================
class BGEEmbeddingFunction:
    """适配 Chroma 接口的真实 BGE 模型"""
    def __init__(self, model_path='./models/bge-small-zh-v1.5'):
        logger.info(f"正在加载向量模型: {model_path}")
        # 如果本地没有，可以换成 'BAAI/bge-small-zh-v1.5' 自动从 HuggingFace 下载
        self.model = SentenceTransformer(model_path)

    def name(self) -> str:
        return "bge_small_zh_v1.5"

    def __call__(self, input: Documents) -> Embeddings:
        # Chroma 要求的接口，返回 list[list[float]]
        embeddings = self.model.encode(input, normalize_embeddings=True)
        return embeddings.tolist()

    def embed_query(self, input: Documents) -> Embeddings:
        return self.__call__(input)


# ==========================================
# 2. 修复后的文本切分算法
# ==========================================
def split_text_fixed(text: str, chunk_size: int = 100, overlap: int = 20) -> List[str]:
    """修复了原代码 end >= len(text) 时的尾部碎片 Bug"""
    if overlap >= chunk_size:
        raise ValueError(f"overlap({overlap}) 必须小于 chunk_size({chunk_size})")
    
    chunks = []
    start = 0
    n = len(text)

    while start < n:
        end = min(start + chunk_size, n)
        chunk = text[start:end].strip()
        # 过滤掉太短的碎片 (比如少于10个字符)
        if len(chunk) >= 10:
            chunks.append(chunk)
        
        # 核心修复：如果已经到了末尾，必须 break
        if end >= n:
            break
            
        start = end - overlap
        
    # 去重并保持原有顺序
    return list(dict.fromkeys(chunks))


# ==========================================
# 3. 知识库构建 (Chroma)
# ==========================================
def build_knowledge_base(doc_path: str, collection_name: str = "rag_demo_real") -> chromadb.Collection:
    # 数据持久化路径
    root = Path(__file__).resolve().parent
    chroma_path = root / "data" / "chroma_rag_pro"
    chroma_path.mkdir(parents=True, exist_ok=True)
    
    client = chromadb.PersistentClient(path=str(chroma_path))
    
    # 强制重建索引（每次运行覆盖旧的）
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass
        
    embedding_fn = BGEEmbeddingFunction()
    collection = client.create_collection(
        name=collection_name,
        embedding_function=embedding_fn
    )

    # 读取文档
    doc_file = Path(doc_path)
    if not doc_file.exists():
        raise FileNotFoundError(f"找不到文档: {doc_path}")
    text = doc_file.read_text(encoding="utf-8")

    # 切分
    chunks = split_text_fixed(text, chunk_size=100, overlap=20)
    logger.info(f"成功切分为 {len(chunks)} 个 chunk")

    # 写入 Chroma
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"source": doc_file.name, "chunk_id": cid} for cid in ids]
    
    collection.add(documents=chunks, ids=ids, metadatas=metadatas)
    return collection


# ==========================================
# 4. 检索与生成 (强约束 Prompt)
# ==========================================
def rag_answer(collection: chromadb.Collection, question: str, top_k: int = 2) -> Dict[str, Any]:
    # 1. 检索 (Chroma 会自动调用 embedding_fn 把 question 向量化)
    result = collection.query(query_texts=[question], n_results=top_k)
    
    # Chroma 返回的是二维列表 (外层是 batch 数量，里层是 top_k)
    docs = result["documents"][0]
    metas = result["metadatas"][0]
    distances = result["distances"][0] if "distances" in result else []

    if not docs:
        return {"answer": "知识库中未找到相关内容。", "sources": []}

    # 2. 拼接带引用的上下文
    context_parts = []
    for i, (doc, meta) in enumerate(zip(docs, metas), start=1):
        # 把相似度（距离）也带进去，方便调试
        dist_info = f" (距离: {distances[i-1]:.4f})" if distances else ""
        context_parts.append(f"[引用{i}]{dist_info}\n来源: {meta.get('source')}\n内容: {doc}")
    
    context = "\n\n".join(context_parts)

    # 3. 强化引用约束的 Prompt
    prompt = f"""请严格基于以下参考资料回答用户问题。

参考资料：
{context}

用户问题：{question}

回答要求：
1. 只能基于参考资料回答，绝对不要编造或使用你的先验知识。
2. 每一个事实性句子末尾，必须标注其依据的引用编号，如 [引用1]。
3. 如果资料中找不到答案，请直接回答“资料中未提及”，不要自行推理扩展。
"""

    # 4. 调用大模型
    load_dotenv()
    client = OpenAI(
        api_key=os.getenv('DASHSCOPE_API_KEY'),
        base_url=os.getenv('DASHSCOPE_BASE_URL')
    )
    model_name = os.getenv('DASHSCOPE_MODEL', 'qwen-turbo')

    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[{'role': 'user', 'content': prompt}],
            temperature=0.1, # 降低温度，减少发散
            max_tokens=800
        )
        answer = response.choices[0].message.content
    except Exception as e:
        logger.error(f"LLM 调用失败: {e}")
        answer = "（大模型调用失败，请检查 API 配置）"

    # 5. 结构化返回
    sources = [{"chunk_id": m.get("chunk_id"), "source": m.get("source"), "content": d} for m, d in zip(metas, docs)]
    return {"answer": answer, "sources": sources}


# ==========================================
# 5. 运行入口
# ==========================================
def main():
    # 准备测试文件
    doc_path = Path("data/agent_notes.txt")
    doc_path.parent.mkdir(parents=True, exist_ok=True)
    
    if not doc_path.exists():
        doc_path.write_text(
            "AI Agent 是一种能够理解任务目标，调用工具并完成任务的软件系统。\n"
            "RAG可以让大模型在回答问题前先检索外部知识库。\n"
            "Embedding 用于将文本转换成向量表示。",
            encoding="utf-8"
        )

    # 构建知识库
    collection = build_knowledge_base(str(doc_path))

    # 测试提问
    question = "RAG为什么需要知识库？"
    print(f"\n========== 用户提问 ==========\n{question}\n")

    result = rag_answer(collection, question, top_k=2)

    print(f"========== AI 回答 ==========\n{result['answer']}\n")
    print("========== 引用来源 ==========")
    for i, src in enumerate(result['sources'], 1):
        print(f"[引用{i}] 来源: {src['source']} | 片段ID: {src['chunk_id']}")
        print(f"       内容: {src['content']}\n")


if __name__ == "__main__":
    main()