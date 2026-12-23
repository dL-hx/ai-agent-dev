"""
提示链模式， 路由模式，计划执行模式
分阶段推理
根据输入动态选择执行路径
先生成计划，逐步执行每一个步骤--->根据执行结果动态调整后续任务

例:报告生成
1. 提纲
2. 正文
"""

# 1-报告生成工作流
class PromptChainWorkflow:
    def generate_outline(self):
        print('阶段1： 生成提纲')
        outline = [
            '背景',
            '核心机制',
            '工程实现',
            '总结',
        ]
        return outline
    
    def generate_report(self, topic, outline):
        print('阶段2: 根据提纲生成正文')
        report = f'围绕主题《{topic}》,根据提纲 {outline} 生成完整技术报告'
        return report

    def run(self, topic):
        outline = self.generate_outline()
        report = self.generate_report(topic, outline)
        return report
    
# workflow = PromptChainWorkflow()
# result = workflow.run('Agent工作流设计')
# print('最终结果:', result)


# 2-学习助手Agent
class PythonAgent:
    def run(self, question):
        return '进入Python技术Agent处理'
    
class DatabaseAgent:
    def run(self, question):
        return '进入数据库Agent处理'    
    
class RouterWorkflow:
    def route(self, question):
        if 'Python' in question:
            return PythonAgent() 
        if 'MySQL' in question:
            return DatabaseAgent()  
        return None
    
    def run(self, question):
        agent = self.route(question)
        if agent is None:
             return '未找到匹配的Agent'    
        return agent.run(question)

# workflow = RouterWorkflow()
# print(workflow.run('讲一下Python函数'))
# print(workflow.run('MySQL索引是什么'))

# 3-生成行业分析报告Agent
class PlanningAgent:
    def create_plan(self, topic):
        print('生成执行计划')
        return [
            '检索行业资料',
            '分析核心趋势',
            '生成报告提纲',
            '撰写完整正文'
        ]

    def excute_step(self, step):
        print('执行步骤:', step)
        return f'{step} 完成'

    def run(self, topic):
        plan = self.create_plan(topic)
        results = []
        for step in plan:
            result = self.excute_step(step)
            results.append(result)
        return results
    
agent = PlanningAgent()
results = agent.run('Agent工作流行业分析')
print('执行结果：')

for item in results:
    print((item))

