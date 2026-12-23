"""
阶段1：解析报告需求
阶段2：检索资料
阶段3：生成提纲
阶段4：撰写报告
最终结果:  这是一份关于Agent工作流设计的技术分析报告


解析请求: {'request': '写一份带资料分析的Agent工作流报告', 'need_outline_only': False, 'need_research': True}
执行资料检索节点
执行提纲生成节点
执行正文生成节点
根据提纲和资料生成完整报告正文
解析请求: {'request': '只要提纲，主题是Agent工作流', 'need_outline_only': True, 'need_research': False}      
执行提纲生成节点
命中条件分支: 只输出提纲
['任务背景', '流程设计', '效果评估']

"""

class ReportWorkflow:
    def understand_requirements(self, user_input):
        print('阶段1：解析报告需求')
        return {
            'topic': user_input,
            'report_type': '技术分析报告',
            'need_research': True
        }
    
    def search_materials(self, state):
        print('阶段2：检索资料')
        state['materials'] = [
            'Agent工作流用于组织多阶段任务',
            '条件分支可根据状态选择执行路径'
        ]
        return state
        
    def build_outline(self, state):
        print('阶段3：生成提纲')
        state['outline'] = [
            '背景',
            '核心机制',
            '工程实现',
            '总结',
        ]
        return state
    
    def write_report(self, state):
        print('阶段4：撰写报告')
        state['draft'] = '这是一份关于Agent工作流设计的技术分析报告'
        return state
    
    def run(self, user_input):
        state = self.understand_requirements(user_input)
        state = self.search_materials(state)
        state = self.build_outline(state)
        state = self.write_report(state)
        return state
    
workflow = ReportWorkflow()
result = workflow.run('写一份Agent工作流设计报告')

# print('最终结果: ', result['draft'])

def run_reort_workflow(user_request):
    state = {
        'request': user_request,
        'need_outline_only': '只要提纲' in user_request,
        'need_research': '资料' in user_request or '分析' in user_request
    }

    print('解析请求:', state)

    if state['need_research']:
        print('执行资料检索节点')
        state['materials'] = ['资料1: 工作流可提升Agent任务可控性']
    print('执行提纲生成节点')
    state['outline'] = ['任务背景', '流程设计', '效果评估']

    if state['need_outline_only']:
        print('命中条件分支: 只输出提纲')
        return state['outline']
    
    print('执行正文生成节点')
    state['draft'] = '根据提纲和资料生成完整报告正文'

    return state['draft']

print(run_reort_workflow('写一份带资料分析的Agent工作流报告'))
print(run_reort_workflow('只要提纲，主题是Agent工作流'))

def check_quality(text):
    if len(text)<30:
        return False, '内容过短'

    if '工程实现' not in text:
        return False, '缺少工程实现'

    return True, '质量通过'

draft = 'Agent工作流用于组织任务'

max_retry = 3

for i in range(max_retry):
    passed, reason = check_quality(draft)
    print('第', i + 1 , '次检查:', reason)
    if passed:
        break
    draft += ' 补充工程实现， 包括任务拆解， 节点调度和状态流转'

    print('执行修订:', draft)

print('最终草稿:', draft)