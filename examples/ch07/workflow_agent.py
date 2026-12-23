"""
工作流与Agent关系
"""
class WorkflowAgent:
    def analyze_requirement(self, user_input):
        print('Agent节点: 解析用户需求')
        return {
            'topic': user_input,
            'need_search': True,
            'target_format': '技术报告'
        }
    def search_materials(self, state):
        print('Agent节点: 选择检索工具并整理资料')
        state['materials'] = [
            'Agent工作流用于组织多阶段任务',
            '条件分支可根据状态选择执行路径'
        ]
        return state
    
    def build_outline(self, state):
        print('Agent节点：根据资料生成提纲')
        state['outline'] = [
            '背景',
            '工作流结构',
            'Agent节点能力',
            '总结',
        ]
        return state
    
    def write_report(self, state):
        print('Agent节点：生成报告正文')
        state['draft'] = '工作流为Agent提供执行框架, Agent为工作流节点提供智能处理能力。'
        return state
    


class ReportWorkflow:
    def __init__(self):
        self.agent = WorkflowAgent()

    def run(self, user_input):
        state = self.agent.analyze_requirement(user_input)
        state = self.agent.search_materials(state)
        state = self.agent.build_outline(state)
        state = self.agent.write_report(state)
        return state  
    

 
workflow = ReportWorkflow()
result = workflow.run('写一份Agent工作流设计报告')
print('最终输出:', result['draft'])
