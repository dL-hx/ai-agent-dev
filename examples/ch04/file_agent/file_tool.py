"""
文件读取工具：
让Agent访问本地文本内容。 模型本身无法直接读取磁盘文件,因此需要借助工具函数完成真实文件访问。

通过文件读取工具： 实现:
文档总结--日志分析--配置读取--知识库预处理

$ python .\examples\ch04\file_agent\file_tool.py
"""

def read_local_text_file(path: str) -> dict:
    """
    读取本地文本文件内容
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        return {
            "success": True,
            "path": path,
            "content": content
        }
    except FileNotFoundError:
        return  {
            "success": False,
            "path": path,
            "error": '文件不存在'
        }
    except Exception as e:
        return  {
            "success": False,
            "path": path,
            "error": str(e)
        }


# 定义工具Schema 让模型可以理解这个工具
# 工具的schema定义
read_file_tool_schema = {
    'type': 'function',
    'function': {
        'name': 'read_local_text_file',
        'description': '读取本地UTF-8编码的文本文件内容,适合于用户要求查看,总结或分析某个TXT文件的场景',
        'parameters': {
            'type': 'object',
            'properties': {
                'path': {
                    'type': 'string',
                    'description': '需要读取的本地文本文件路径,例如data/note.txt'
                },
            },
            'required': ['path']
        }
    }
}


if __name__ == '__main__':
    print(read_local_text_file('data/note.txt'))
