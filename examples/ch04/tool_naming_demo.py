"""
第4章  4.3 工具名称,描述与参数理解

$ python examples\ch04\tool_naming_demo.py

 你之前学的做法（紧耦合：自己搓轮子）
你的 Agent 代码必须知道每一个工具的细节：

 MCP 的做法（解耦：即插即用）
在 MCP 的架构中,工具（Server）和 Agent（Client）是彻底分离的。

1. 写一个独立的“文件系统 MCP Server”
"""

# 写入普通函数
def read_local_text_file(path: str) -> dict:
    """
    读取本地文本文件内容
    """
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    return {
        "success": True,
        "path": path,
        "content": content
    }


# 运行函数进行测试
result = read_local_text_file('data/note.txt') # {'success': True, 'path': 'data/note.txt', 'content': 'AI Agent 可以通过工具调用读取文件, 查询数据和执行任务'}
print(result)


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


