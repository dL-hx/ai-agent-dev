"""
工具调用后,输出日志

记录Agent 调用了什么工具,传入什么参数, 返回什么结果,是否执行成功

接收用户输入, 输出日志

输出：

{
  "time": "2026-12-06 17:03:12",
  "tool": "read_text_file",
  "args": {
    "path": "data/note.txt"
  },
  "result": {
    "success": true,
    "content": "AI Agent 可以通过工具调用访问外部系统"
  }
}

"""

import json
from datetime import datetime

def log_tool_call(tool_name, tool_args, tool_result):
    log = {
        'time': datetime.now().strftime(
            '%Y-%m-%d %H:%M:%S'
        ),
        'tool': tool_name,
        'args': tool_args,
        'result': tool_result,
    }
    print(json.dumps(
        log,
        ensure_ascii=False,
        indent=2
    ))

# 调用工具之后记录日志
tool_args = {
    'path': 'data/note.txt'
}

tool_result = {
    'success': True,
    'content': 'AI Agent 可以通过工具调用访问外部系统'
}


log_tool_call(
    'read_text_file',
    tool_args,
    tool_result
)