"""
报告生成工作流Agent

----

开始生成报告提纲
{'topic': 'Agent工作流设计', 'outline': ['背景与发展趋势', '工作流核心结构', '任务调度机制', '多Agent协同', '工程实现与优化', '总结'], 'material_count': 2}
生成章节: 工作流核心结构
检查章节: 工作流核心结构
检查结果: 检查通过
----------------------------------------
生成章节: 任务调度机制
检查章节: 任务调度机制
检查结果: 检查通过
----------------------------------------
生成章节: 工程实现与优化
检查章节: 工程实现与优化
检查结果: 检查通过
----------------------------------------
{'工作流核心结构': '工作流核心结构围绕Agent工作流设计展开, 重点说明其在Agent工作流中的作用，运行逻辑和工程价值。', '任务调度机制': '任务调度机制围
绕Agent工作流设计展开, 重点说明其在Agent工作流中的作用，运行逻辑和工程价值。', '工程实现与优化': '工程实现与优化围绕Agent工作流设计展开, 重点说明 
其在Agent工作流中的作用，运行逻辑和工程价值。'}

"""

# 生成大纲节点
class OutlineGenerator:
    def generate(self, topic, materials):
        print('开始生成报告提纲')
        outline = [
            '背景与发展趋势',
            '工作流核心结构',
            '任务调度机制',
            '多Agent协同',
            '工程实现与优化',
            '总结'
        ]
        return {
            'topic': topic,
            'outline': outline,
            'material_count': len(materials),
        }
generator = OutlineGenerator()
result = generator.generate(
    topic='Agent工作流设计',
    materials=[
        '工作流用于组织多阶段任务',
        '多Agent系统需要任务调度机制'
    ]
)

print(result)
class ContentNode:
    def generate(self, section_title, topic):
        print('生成章节:', section_title)
        content = f'{section_title}围绕{topic}展开, 重点说明其在Agent工作流中的作用，运行逻辑和工程价值。'
        return content

class CheckNode:
    def check(self, section_title, content):
        print('检查章节:', section_title)
        if len(content) < 40:
            return False, '内容过短'
        if section_title not in content:
            return False, '章节主题缺失'
        return True, '检查通过'

outline = ['工作流核心结构', '任务调度机制', '工程实现与优化']

content_node = ContentNode()

check_node = CheckNode()

report = {}

for section in outline:
    content = content_node.generate(section, 'Agent工作流设计')
    passed, reason = check_node.check(section, content)

    if not passed:
        content = content + ' 补充该部分的关键机制， 输入输出关系与落地方式。'

    report[section] = content

    print('检查结果:', reason)
    
    print('-'*40)


print(report)