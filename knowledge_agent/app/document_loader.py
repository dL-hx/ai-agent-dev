# 负责文档读取，文档解析，文本切分
import os
from pathlib import Path
from typing import List
from pypdf import PdfReader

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

# 按固定长度切分, 无重叠
def split_fixed(text: str, chunk_size: int = 80) -> List[str]:
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunk = text[i:i + chunk_size].strip()
        if chunk:
            chunks.append(chunk)
    return chunks


# 滑动窗口切分有重叠
def split_txt(text: str, chunk_size:int=200, overlap:int=50)->List[str]:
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


def load_documents(path):
    all_docs = []
    for file_name in os.listdir(path):
        file_path = os.path.join(path, file_name)

        # 只处理文件，且只读取 txt/md
        if not os.path.isfile(file_path):
            continue
        if not file_name.lower().endswith(('.txt', '.md')):
            continue

        with open(file_path, 'r', encoding='utf-8') as f:
            all_docs.append(f.read())

    return all_docs