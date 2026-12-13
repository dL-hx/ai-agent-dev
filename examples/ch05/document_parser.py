"""
写入文档解析和切分代码


文档解析：把文件内容提取为纯文本
文本切分：负责把长文本拆分为适合检索的小片段

"""

# 写入文档解析与切分代码
from pathlib import Path
from typing import List
from pypdf import PdfReader

def parse_txt(path: str) -> str:
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f'文件不存在: {path}')
    return file_path.read_text(encoding='utf-8')


def parse_pdf(path: str) -> str:
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f'文件不存在: {path}')
    
    reader = PdfReader(str(file_path))

    pages = []

    for page in reader.pages:
        text = page.extract_text() or ''
        pages.append(text)
    return '\n'.join(pages)

def split_txt(text: str, chunk_size:int=80, overlap:int=20)->List[str]:
    if overlap >= chunk_size:
      raise ValueError(f"overlap({overlap}) 必须小于 chunk_size({chunk_size})")
    
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = end - overlap
    return chunks

if __name__ == '__main__':
    text = parse_txt('data/agent_notes.txt')
    print('解析后的文本：')
    print(text)

    chunks = split_txt(text, chunk_size=50, overlap=10)

    print('\n切分后的文本片段:')

    for index, chunk in enumerate(chunks, start=1):
        print(f'片段{index}: {chunk}')

