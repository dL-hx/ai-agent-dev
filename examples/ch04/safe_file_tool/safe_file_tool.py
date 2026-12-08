r"""
工具调用控制：
1. 参数校验与异常处理
2. 工具调用日志与工具调用次数限制

创建文件读取工具safe_file_tool.py
python examples\ch04\safe_file_tool\safe_file_tool.py

{'success': True, 'path': 'data/note.txt', 'content': 'AI Agent 可以通过工具调用读取文件, 查询数据和执行任务'}

{'success': False, 'error': '文件不存在'}

{'success': False, 'error': '参数校验失败', 'detail': '1 validation error for ReadFileInput\npath\n  Input should be a valid string [type=string_type, input_value=None, input_type=NoneType]\n    For further information visit https://errors.pydantic.dev/2.14/v/string_type'}
"""

# 写入工具代码
from pydantic import BaseModel, ValidationError
from pathlib import Path

class ReadFileInput(BaseModel):
    path: str


def read_text_file(path: str) -> dict:
    try:
        params = ReadFileInput(path=path)
        file_path = Path(params.path)
        if not file_path.exists():
            return {
                'success': False,
                'error': '文件不存在'
            }
        content = file_path.read_text(encoding='utf-8')
        return {
                'success': True,
                'path': path,
                'content': content
        }
    except ValidationError as e:
        return  {
            "success": False,
            "error": '参数校验失败',
            "detail": str(e)
        }
    except Exception as e:
        return  {
            "success": False,
            "error": str(e)
        }
    
print(read_text_file('data/note.txt'))
# print(read_text_file('data/note1.txt'))
# print(read_text_file(None))
