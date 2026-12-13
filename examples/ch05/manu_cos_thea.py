import numpy as np
from sentence_transformers import SentenceTransformer

chunks = [
    'AI Agent 是一种能够理解任务目标， 调用工具并完成任务的软件系统。',
    'RAG可以让大模型在回答问题前先检索外部知识库。',
    '文本切分能够把长文本拆成多个较短的片段，便于后续向量化和检索。'
]

model = SentenceTransformer('BAAI/bge-small-zh-v1.5')
chunk_vectors = model.encode(chunks) # 得到 (3, 512)

# 用户的提问
query = "外挂知识库是什么意思？"
query_vector = model.encode([query])[0] # 得到 (512,)

# 手写余弦相似度公式（向量点积 / 模长乘积）
def cosine_similarity(v1, v2):
    dot_product = np.dot(v1, v2)
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)
    return dot_product / (norm1 * norm2)

# 挨个算相似度
print(f"用户问题: {query}")
for i, chunk_vector in enumerate(chunk_vectors):
    score = cosine_similarity(query_vector, chunk_vector)
    print(f"与片段 {i+1} 的相似度: {score:.4f} | 片段: {chunks[i][:15]}...")