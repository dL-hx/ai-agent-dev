r"""
初始化数据库文件


 python .\examples\ch04\db_agent\init_db.py
"""

import sqlite3

conn = sqlite3.connect('data/users.db')
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
               id INTEGER PRIMARY KEY,
               name TEXT,
               role TEXT
            )
""")

cursor.execute("""
 INSERT INTO users (name, role)
 VALUES
               ('张三', '开发工程师'),
               ('李四', '产品经理')
""")

conn.commit()
conn.close()

print('数据库初始化完成')

