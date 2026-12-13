r"""
RAG 问答 Agent


输出
(3, 512)
3
[[1 2]]
RAG可以让大模型在回答问题前先检索外部知识库。
文本切分能够把长文本拆成多个较短的片段，便于后续向量化和检索。
[(np.float32(0.4053085), 0), (np.float32(0.7010829), 1), (np.float32(0.41714305), 2)]
手写公式算出的索引: [1, 2]
RAG可以让大模型在回答问题前先检索外部知识库。
文本切分能够把长文本拆成多个较短的片段，便于后续向量化和检索。

"""

# 准备文本片段
chunks = [
    'AI Agent 是一种能够理解任务目标， 调用工具并完成任务的软件系统。',
    'RAG可以让大模型在回答问题前先检索外部知识库。',
    '文本切分能够把长文本拆成多个较短的片段，便于后续向量化和检索。'
]

# 使用Embedding模型生成向量
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('BAAI/bge-small-zh-v1.5')
embeddings = model.encode(chunks)
# 运行结果
print(embeddings.shape) # (3, 512)

# 建立Faiss向量索引
import faiss
import numpy as np
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(
    np.array(embeddings).astype('float32')
)

print(index.ntotal)

# 添加测试向量，验证用户问题
query = "知识库为什么能帮助大模型"
query_embedding = model.encode([query])
distance, indices = index.search(
    np.array(query_embedding).astype('float32'),
    k=2
)

print(indices) # [[1 2]

# 这里表示最相关的是第二段，第三段文本
# 输出结果
for idx in indices[0]:
    print(chunks[idx])

# 输出
# [       'RAG可以让大模型在回答问题前先检索外部知识库。',
#  '文本切分能够把长文本拆成多个较短的片段，便于后续向量化和检索。']

print('--------')

# 手写余弦相似度公式（向量点积 / 模长乘积）
def cosine_similarity(v1, v2):
    dot_product = np.dot(v1, v2)
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)
    return dot_product / (norm1 * norm2)

# 提取一维的问题向量
q_vec = query_embedding[0]

# 1. 计算所有片段的得分并记录索引
scores = []
for i, chunk_vector in enumerate(embeddings):
    score = cosine_similarity(q_vec, chunk_vector)
    scores.append((score, i))

    
# 2. 按照相似度从高到低排序（降序）
scores.sort(key=lambda x: x[0], reverse=True)

# 3. 取前 K 个（对应 Faiss 的 k=2）
top_k = 2
top_indices = [idx for _, idx in scores[:top_k]]

# 打印结果对比
print(f"手写公式算出的索引: {top_indices}") 
# 打印结果应该也是 [1, 2]

# 输出结果
for idx in top_indices:
    print(chunks[idx])