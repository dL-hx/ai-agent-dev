"""
真实场景模拟版：Agent 工作流中的调用过程
在真实的 AI Agent 开发中（如参考内容中提到的“程序化工具调用”）,
工具调用通常嵌入在一个‌控制循环‌中。Agent 会根据大模型的决策来决定是否调用工具,而计数器用于防止模型陷入无限调用工具的死循环。

🚀 Agent 启动,开始处理任务...

[Step 1] LLM 决策: CALL_TOOL
   📊 计数器更新: 1/3
   ⚙️ 正在执行工具: search_api_1 ...
   📥 获取结果: search_api_1_result

[Step 2] LLM 决策: CALL_TOOL
   📊 计数器更新: 2/3
   ⚙️ 正在执行工具: search_api_2 ...
   📥 获取结果: search_api_2_result

[Step 3] LLM 决策: CALL_TOOL
   📊 计数器更新: 3/3
   ⚙️ 正在执行工具: search_api_3 ...
   📥 获取结果: search_api_3_result

[Step 4] LLM 决策: FINISH
   🏁 任务完成,退出循环。

✅ 最终统计：共成功调用工具 3 次

"""
import time

MAX_TOOL_CALLS = 3
tool_call_count = 0

def mock_llm_decision(step):
    """模拟大模型决策：前3步要求调用工具,第4步要求结束"""
    if step < 3:
        return "CALL_TOOL"
    else:
        return "FINISH"

def execute_tool(tool_name):
    """模拟执行具体工具"""
    print(f"   ⚙️ 正在执行工具: {tool_name} ...")
    time.sleep(0.5) # 模拟网络延迟
    return f"{tool_name}_result"

print("🚀 Agent 启动,开始处理任务...\n")

step = 0
while True:
    step += 1
    decision = mock_llm_decision(step)
    
    print(f"[Step {step}] LLM 决策: {decision}")
    
    if decision == "CALL_TOOL":
        # 1. 检查限制
        if tool_call_count >= MAX_TOOL_CALLS:
            print(f"   ⛔ 错误：已达到最大工具调用限制 ({MAX_TOOL_CALLS}),强制终止。")
            break
        
        # 2. 执行计数增加
        tool_call_count += 1
        print(f"   📊 计数器更新: {tool_call_count}/{MAX_TOOL_CALLS}")
        
        # 3. 真实调用工具
        result = execute_tool(f"search_api_{step}")
        print(f"   📥 获取结果: {result}\n")
        
    elif decision == "FINISH":
        print("   🏁 任务完成,退出循环。")
        break
    
    else:
        print("   ❓ 未知决策,退出。")
        break

print(f"\n✅ 最终统计：共成功调用工具 {tool_call_count} 次")
