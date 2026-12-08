"""
计算器工具
理解工具定义, 参数生成, 函数执行  , 结果回填 完整流程

"""
# 定义工具函数
def calculator_add(a: float, b:float)-> dict:
    return {
        'success': True,
        'result': a + b
    }


# 定义工具Schema 让模型可以理解这个工具
CALCULATOR_ADD_SCHEMA = {
    'type': 'function',
    'function': {
        'name': 'calculator_add',
        'description': '计算两个整数相加的结果',
        'parameters': {
            'type': 'object',
            'properties': {
                'a': {
                    'type': 'number',
                    'description': '第一个整数'
                },
                'b': {
                    'type': 'number',
                    'description': '第二个整数'
                },
            },
            'required': ['a', 'b']
        }
    }
}


if __name__ == '__main__':
    print(calculator_add(23, 58))
