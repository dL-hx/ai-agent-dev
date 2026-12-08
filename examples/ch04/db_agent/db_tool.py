r"""
创建数据库查询工具
"""
import sqlite3


# 定义工具函数
def query_user(name: str) -> dict:
    conn = sqlite3.connect('data/users.db')
    cursor = conn.cursor()

    cursor.execute(
        'SELECT name, role FROM users WHERE name=?',
        (name, )
    )
    row = cursor.fetchone()
    conn.close()

    if(row):
        return {
            'success': True,
            'name': row[0],
            'role': row[1]
        }
    return {
            'success': False,
            'error': '用户不存在'
    }



# 定义工具Schema 让模型可以理解这个工具

query_user_schema = {
    'type': 'function',
    'function': {
        'name': 'query_user',
        'description': '根据姓名查询用户信息',
        'parameters': {
            'type': 'object',
            'properties': {
                'name': {
                    'type': 'string',
                    'description': '用户姓名'
                },
            },
            'required': ['name']
        }
    }
}

