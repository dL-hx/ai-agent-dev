from pdf_reader import parse_pdf, split_txt

from sentence_transformers import SentenceTransformer
import faiss
import json
import numpy as np

# 读取pdf文本
document_text = parse_pdf('data/agent_book.pdf')
print(document_text[:300])

# 文本切分
chunks = split_txt(document_text, chunk_size=100,overlap=20)


chunk_records = []
# 输出切分结果 build_chunks.py
for index, chunk in enumerate(chunks, start=1):
    chunk_records.append({
        'chunk_id': f"chunk_{index}",
        'source': 'data/agent_notes.txt',
        'content': chunk
    })


# chunk 生成embedding向量 ，建立faiss索引 rag_agent.py
model = SentenceTransformer('./models/bge-small-zh-v1.5')
chunk_embeddings = model.encode(chunks)
# texts = [
#       item['content'] for item in chunks
# ]

# 建立Faiss向量索引
dimension =  chunk_embeddings.shape[1]  # 维度
index = faiss.IndexFlatL2(dimension)
index.add(
    np.array(chunk_embeddings).astype('float32')
)


#  保存文本Faiss索引
faiss.write_index(index, 'data/knowledge.index')

# 保存文本元数据
with open('data/chunks_metadata.json', 'w', encoding='utf-8') as f:
        json.dump(chunk_records, f, ensure_ascii=False, indent=2)

# print(json.dumps(chunk_records,  ensure_ascii=False, indent=2))

print('本地知识库构建完成')


query = "RAG为什么需要知识库?"
query_embedding = model.encode([query])



# 加载faiss索引和元数据
index = faiss.read_index('data/knowledge.index')

# 保存文本元数据
with open('data/chunks_metadata.json', 'r', encoding='utf-8') as f:
        chunks = json.load(f)




# 用户提出问题：
# 添加测试向量，验证用户问题
distance, indices = index.search(
    np.array(query_embedding).astype('float32'),
    k=2
)



# 输出最相似的chunk
retrieved_chunks = []
for idx in indices[0]:
    print(chunks[idx])
    retrieved_chunks.append(chunks[idx])

print(retrieved_chunks)


# 将检索结果拼接为带引用编号的上下文
context_parts = []
for i, item in enumerate(retrieved_chunks, start=1):
    context_parts.append(f"[引用{i}]  来源：{item['source']}, 片段:{item['chunk_id']} \n {item['content']}")

context = '\n\n'.join(context_parts)
print(context)

# 调用大模型生成回答 rag_agent.py


prompt=f"""
资料：
    {context}
问题:
    {query}

回答要求：
1. 只能基于资料回答；
2. 如果资料不足，需要明确说明；
3. 回答中使用[引用1]、[引用2]标明依据.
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
Loading weights: 100%|███████████████████████████████████████████████████████████████████████████████████████████████| 71/71 [00:00<00:00, 1523.63it/s]
本地知识库构建完成
{'chunk_id': 'chunk_1', 'source': 'data/agent_notes.txt', 'content': 'AI Agent 是一种能够理解任务目标， 调用工具并完成任务的软件系统。 \nRAG 可以让大模
型在回答问题前先检索外部知识库。 \nEmbedding 用于将文本转换成向量表示。'}
{'chunk_id': 'chunk_2', 'source': 'data/agent_notes.txt', 'content': '本转换成向量表示。'}
[{'chunk_id': 'chunk_1', 'source': 'data/agent_notes.txt', 'content': 'AI Agent 是一种能够理解任务目标， 调用工具并完成任务的软件系统。 \nRAG 可以让大模
型在回答问题前先检索外部知识库。 \nEmbedding 用于将文本转换成向量表示。'}, {'chunk_id': 'chunk_2', 'source': 'data/agent_notes.txt', 'content': '本转换 
成向量表示。'}]
[引用1]  来源：data/agent_notes.txt, 片段:chunk_1
 AI Agent 是一种能够理解任务目标， 调用工具并完成任务的软件系统。
RAG 可以让大模型在回答问题前先检索外部知识库。
Embedding 用于将文本转换成向量表示。

[引用2]  来源：data/agent_notes.txt, 片段:chunk_2
 本转换成向量表示。
RAG需要知识库，因为其工作原理是在回答问题前先检索外部知识库中的信息[引用1]。通过检索知识库，RAG能够获取与问题相关的上下文或事实，从而提升大模型回答的准
确性和相关性。然而，资料中未详细说明知识库的具体作用机制或为何必须依赖外部知识库，因此无法进一步补充细节[引用1]。
"""