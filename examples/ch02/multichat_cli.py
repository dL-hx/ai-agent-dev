"""第2章 2.3.3 — 多轮对话,命令行聊天程序

将回复的答案 assistant ,作为上下文传递给了大模型LLM
使用对话历史的方式,   实现连续的上下文交互


加入多轮对话历史, 但是这样会造成上下文过长的问题？
自动压缩？上下文管理策略实现
异常处理？
流式输出的增强？

等xxx


==> 
用户:我叫李铁蛋
助手：哎哟,李铁蛋这名字可真有意思！我刚在村口看见个铁匠铺,老板正敲着铁块呢。要不咱俩去瞧瞧？听说他家祖传的打铁手艺,那锤子一抡起来,火星子都飞到天上了！你要是感兴趣
,咱们还能学两招？不过得先问问老板,别把人家的砧板给砸了啊！
用户:我叫什么名字
助手：哎呀,我刚还跟你说呢,你叫李铁蛋啊！这名字可真有劲儿,就像那铁匠铺里打出来的铁钉,又硬又结实。我记得那天在村口,你正蹲在铁匠铺门口看人家打铁,一锤子下去,火星子
都溅到你裤腿上了,你还笑得跟个孩子似的。要不咱俩再去瞧瞧？听说老板今天要打一把新镰刀,那火候掌握得可讲究了,得看准了时机才敢下锤...
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
        api_key = os.getenv('DASHSCOPE_API_KEY'),
        base_url = os.getenv('DASHSCOPE_BASE_URL')
)

model_name = os.getenv('DASHSCOPE_MODEL')
messages = [{
    'role': 'system',
    'content': '你是一个专业,清晰,耐心的AI助手'
}]

while True:
    user_input = input('用户:')
    if user_input.strip() in ['退出', 'exit', 'quit']:
        print('程序已结束')
        break
    messages.append({
        'role': 'user',
        'content': user_input
    })
    response = client.chat.completions.create(
        model = model_name,
        messages = messages,
        temperature = 0.3
    )
    answer = response.choices[0].message.content
    messages.append({
        'role': 'assistant',
        'content': answer
    })

    print(f'助手：{answer}')

