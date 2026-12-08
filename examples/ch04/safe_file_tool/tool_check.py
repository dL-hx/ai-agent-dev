"""
加入了单工具调用次数限制,单工具最大任务调用数,  接口频率限制等机制

增加调用次数的伪代码：
"""

MAX_TOOL_CALLS = 3
tool_call_count = 0



# 模拟进行 5 次调用尝试（超过最大限制,以展示拦截效果）
for i in range(5):
    # 每次调用前检查
    if tool_call_count >= MAX_TOOL_CALLS:
        print('工具调用次数超过限制')
        break  
    else:
        tool_call_count += 1
        print(f'当前调用次数: {tool_call_count}')
        
    print() # 空行分隔





