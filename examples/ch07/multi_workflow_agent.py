"""
多Agent工作流


研究Agent：检索并整理资料
写作Agent：生成正文
审校Agent: 检查内容质量
审校结果: {'passed': True, 'comment': '质量通过'}

"""

class ResearchAgent:
    def run(self, topic):
        print('研究Agent：检索并整理资料')
        return ['资料A', '资料B']


class WriterAgent:
    def run(self, materials):
        print('写作Agent：生成正文')
        return '根据资料生成的报告正文'
    

class ReviewAgent:
    def run(self, draft):
        print('审校Agent: 检查内容质量')
        return {
            'passed': True,
            'comment': '质量通过'
        }


materials = ResearchAgent().run('Agent工作流')
draft = WriterAgent().run(materials)
review = ReviewAgent().run(draft)


print('审校结果:', review)