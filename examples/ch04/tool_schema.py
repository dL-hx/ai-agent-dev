
# 工具函数的定义

add_tool_schema = {
    'type': 'function',
    'function': {
        'name': 'calculator_add',
        'description': '计算两个整数相加的结果',
        'parameters': {
            'type': 'object',
            'properties': {
                'a': {
                    'type': 'integer',
                    'description': '第一个整数'
                },
                'b': {
                    'type': 'integer',
                    'description': '第二个整数'
                },
            },
            'required': ['a', 'b']
        }
    }
}