r"""
为了让切分结果适合后续检索，可以把每个片段组织成带有编号的数据结构

python examples\ch05\build_chunks.py

"""

import json
from document_parser import parse_txt, split_txt

text = parse_txt('data/agent_notes.txt')
chunks = split_txt(text, chunk_size=50, overlap=10)
chunk_records = []

for index, chunk in enumerate(chunks, start=1):
    chunk_records.append({
        'chunk_id': f"chunk_{index}",
        'source': 'data/agent_notes.txt',
        'content': chunk
    })

# 写入json 文件 
with open('data/chunks.json', 'w', encoding='utf-8') as f:
        json.dump(chunk_records, f, ensure_ascii=False, indent=2)


print('文本切分完成，结果已保存到data/chunks.json')
print(json.dumps(chunk_records,  ensure_ascii=False, indent=2))

"""
文本切分完成，结果已保存到data/chunks.json
[
  {
    "chunk_id": "chunk_1",
    "source": "data/agent_notes.txt",
    "content": "AI Agent 是一种能够理解任务目标， 调用工具并完成任务的软件系统。\nRAG可以让大模型在回答"
  },
  {
    "chunk_id": "chunk_2",
    "source": "data/agent_notes.txt",
    "content": "G可以让大模型在回答问题前先检索外部知识库。\n文本切分能够把长文本拆成多个较短的片段，便于后续向量化"
  },
  {
    "chunk_id": "chunk_3",
    "source": "data/agent_notes.txt",
    "content": "片段，便于后续向量化和检索。"
  }
]
"""