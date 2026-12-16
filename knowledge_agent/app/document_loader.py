# 负责文档读取，文档解析，文本切分
import os
from pathlib import Path
from typing import List
from pypdf import PdfReader
from docx import Document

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


def parse_txt(path: str) -> str:
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f'文件不存在: {path}')

    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def parse_md(path: str) -> str:
    # md 就是纯文本，直接按文本读取
    return parse_txt(path)


def parse_docx(path: str) -> str:
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f'文件不存在: {path}')

    doc = Document(str(file_path))

    texts = []
    # 读取段落
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            texts.append(text)
    # 读取表格
    for table in doc.tables:
        for row in table.rows:
            cells = []
            for cell in row.cells:
                cells.append(cell.text.strip())
            if any(cells):
                texts.append(' | '.join(cells))
    return '\n'.join(texts)


# 统一解析入口：按扩展名调用对应的解析函数
def parse_document(path: str) -> str:
    name = path.lower()
    if name.endswith('.pdf'):
        return parse_pdf(path)
    if name.endswith('.docx'):
        return parse_docx(path)
    if name.endswith(('.txt', '.md')):
        return parse_txt(path)
    raise ValueError(f'不支持的文件类型: {path}')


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