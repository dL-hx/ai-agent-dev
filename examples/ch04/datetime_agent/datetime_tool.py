# 定义工具函数
from datetime import datetime, timedelta

def get_current_datetime() -> dict:
    now = datetime.now()
    return {
        'success': True,
        'datetime': now.strftime('%Y-%m-%d %H:%M:%S'),
        'date': now.strftime('%Y-%m-%d'),
        'time': now.strftime('%H:%M:%S'),
    }

def add_days(days:int) -> dict:
    target = datetime.now() + timedelta(days=days)
    return {
        'success': True,
        'days': days,
        'target_date': target.strftime('%Y-%m-%d'),
    }


# 定义工具Schema 让模型可以理解这个工具

get_current_datetime_schema = {
    'type': 'function',
    'function': {
        'name': 'get_current_datetime',
        'description': '获取当前本地日期和时间',
        'parameters': {
            'type': 'object',
            'properties': {
            },
        }
    }
}



add_days_schema = {
    'type': 'function',
    'function': {
        'name': 'add_days',
        'description': '根据当前日期计算若干天后的日期,当你需要进行任何日期加减、计算未来的某一天时,必须使用此工具。请勿依赖你自己的计算能力,因为你可能会算错闰年或跨月',
        'parameters': {
            'type': 'object',
            'properties': {
                'days': {
                    'type': 'integer',
                    'description': '需要向后推算的天数'
                },
            },
            'required': ['days']
        }
    }
}



if __name__ == '__main__':
    print(get_current_datetime())
    print(add_days(3))
