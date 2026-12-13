r"""
RAG 问答 Agent
准备知识库文本
用户提问
---》向量检索
---》LLM调用
---》输出结果

python examples\ch05\rag_agent.py
"""
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# 准备文本片段
chunks = [
    'AI Agent 是一种能够理解任务目标， 调用工具并完成任务的软件系统。',
    'RAG可以让大模型在回答问题前先检索外部知识库。',
    '文本切分能够把长文本拆成多个较短的片段，便于后续向量化和检索。'
]
# 使用Embedding模型生成向量
# model = SentenceTransformer('BAAI/bge-small-zh-v1.5')
model = SentenceTransformer('./models/bge-small-zh-v1.5')
chunk_embeddings = model.encode(chunks)

query = "RAG为什么能够提高回答的准确性?"
query_embedding = model.encode([query])

# 建立Faiss向量索引
index = faiss.IndexFlatL2(chunk_embeddings.shape[1] )
index.add(
    np.array(chunk_embeddings).astype('float32')
)

# 添加测试向量，验证用户问题
distance, indices = index.search(
    np.array(query_embedding).astype('float32'),
    k=2
)

print(indices) # [[1 2]

# 输出最相似的chunk
retrieved_chunks = []
for idx in indices[0]:
    print(chunks[idx])
    retrieved_chunks.append(chunks[idx])



print(retrieved_chunks)

# 调用大模型
context = "\n".join(retrieved_chunks)
prompt=f"""
请基于以下知识库内容回答问题。
知识库内容：
    {context}
用户问题:
    {query}
"""

from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

model_name = os.getenv('DASHSCOPE_MODEL')

messages = [
            {'role': 'user', 'content': prompt}
        ]
response = client.chat.completions.create(
    model = model_name,
    messages = messages,
)


answer = response.choices[0].message.content

print(f'{answer}')



"""

Loading weights: 100%|███████████████████████████████████████████████████████████████████████████████████████████████| 71/71 [00:00<00:00, 1146.53it/s]
[[1 0]]
RAG可以让大模型在回答问题前先检索外部知识库。
AI Agent 是一种能够理解任务目标， 调用工具并完成任务的软件系统。
['RAG可以让大模型在回答问题前先检索外部知识库。', 'AI Agent 是一种能够理解任务目标， 调用工具并完成任务的软件系统。']
RAG（Retrieval-Augmented Generation，检索增强生成）能够提高回答的准确性，主要是因为它在大模型生成答案之前，先从外部知识库中检索与问题相关的最新、最准确 
的信息。这样做的优势在于：

1. **引入实时和权威信息**：大模型在训练时使用的数据存在时间限制，无法涵盖最新的知识。RAG通过检索外部知识库（如维基百科、专业数据库等），可以获取最新、可
靠的事实信息，从而避免因模型“知识过时”导致的回答错误。

2. **减少幻觉（Hallucination）**：大模型有时会“编造”看似合理但不真实的内容。RAG通过引入可验证的外部信息作为依据，使生成的回答有据可依，显著降低幻觉现象 
，提升回答的真实性。

3. **增强上下文相关性**：RAG根据用户问题动态检索最相关的文档片段，并将其作为输入提供给生成模型，使模型的回答更加精准、贴合问题背景。

4. **支持领域特定知识**：对于专业领域（如医学、法律、金融），通用大模型可能缺乏足够深度的知识。RAG可以通过接入特定领域的知识库，实现更专业、准确的回答。

综上所述，RAG通过将外部知识检索与大模型生成能力结合，使回答不仅基于模型自身训练数据，还融合了外部可信信息，从而有效提高了回答的准确性与可靠性。
"""