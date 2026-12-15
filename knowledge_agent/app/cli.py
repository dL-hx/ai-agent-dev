r"""
cli

$ cd knowledge_agent
$ python -m app.cli


---
单条向量写入完成: doc_001
自主智能体是一种能够自动感知环境、拆解复杂任务、规划执行步骤并调用工具完成目标的 AI 系统 [引用1]。它具备自主性，能够独立处理复杂任务，通过感知环境和规划
行动来实现既定目标。

引用来源：
[引用1] 来源文件: rag.pdf | chunk_index: 25

引用信息:
[1] rag.pdf Chunk-25
[2] rag.pdf Chunk-24
[3] doc_001 Chunk-0
"""

from app.document_loader import load_documents,parse_pdf,split_txt,split_fixed
from app.embedding import build_embedding
from app.vector_store import save_vector, save_chunks, get_collect_len, delete_by_source
from app.rag_chain import ask_agent

# 文档加载
docs  = load_documents('./documents')

# 文本向量化
vector = build_embedding('自主智能体能够自动拆解复杂任务')

# 向量写入数据库
save_vector(doc_id = 'doc_001', text = '自主智能体能够自动拆解复杂任务', vector=vector)

answer = ask_agent('什么是自主智能体?')
print(answer) # 自主智能体是一种能够自动拆解复杂任务的智能系统。它具备自主决策和执行能力，能够在没有人类直接干预的情况下，分析任务需求、规划行动步骤，并完成复杂任务。
