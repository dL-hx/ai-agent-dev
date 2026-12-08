r"""
创建统一工具注册中心
"""
from tools.calculator_tool import (calculator_add, CALCULATOR_ADD_SCHEMA)
from tools.datetime_tool import (get_current_datetime, add_days, GET_CURRENT_DATETIME_SCHEMA, ADD_DAYS_SCHEMA)
from tools.db_tool import (query_user, QUERY_USER_SCHEMA)
from tools.file_tool import (read_local_text_file, READ_FILE_TOOL_SCHEMA)

# 定义工具表
TOOLS = {
    'calculator_add': calculator_add,
    'get_current_datetime': get_current_datetime,
    'add_days': add_days,
    'query_user': query_user,
    'read_local_text_file': read_local_text_file,
}


# 定义工具Schema
tool_schemas = [
    CALCULATOR_ADD_SCHEMA,
    GET_CURRENT_DATETIME_SCHEMA,
    ADD_DAYS_SCHEMA,
    QUERY_USER_SCHEMA,
    READ_FILE_TOOL_SCHEMA
]

print(tool_schemas)

# tool_schemas = [CALCULATOR_ADD_SCHEMA] + [GET_CURRENT_DATETIME_SCHEMA] + [ADD_DAYS_SCHEMA] + [QUERY_USER_SCHEMA] + [READ_FILE_TOOL_SCHEMA]

# print(tool_schemas)

