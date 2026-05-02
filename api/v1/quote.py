"""
Vercel Serverless Function - API v1 工具询价
"""

import json

# 工具定价配置
TOOL_PRICING = {
    'chat-analyzer': {
        'price': 0.05,
        'unit': '次',
        'description': '聊天记录鉴定师-一次分析',
        'module': 'chat_analyzer',
        'options': {
            'relationship_type': ['暧昧', '恋爱', '已婚', '朋友']
        }
    },
    'ex-judge': {
        'price': 0.05,
        'unit': '次',
        'description': '前任审判官-一次审判',
        'module': 'ex_analyzer',
        'options': {
            'trial_style': ['温和', '标准', '严酷']
        }
    },
    'wake-up-call': {
        'price': 0.03,
        'unit': '次',
        'description': '骂醒热线-一次唤醒',
        'module': 'wake_up',
        'options': {
            'intensity': ['温柔', '毒舌', '极限']
        }
    },
    'workplace-translator': {
        'price': 0.03,
        'unit': '次',
        'description': '职场翻译器-一次翻译',
        'module': 'workplace_translator',
        'options': {
            'mode': ['decode', 'encode']
        }
    },
    'argue-simulator': {
        'price': 0.05,
        'unit': '次',
        'description': '吵架模拟器-一次模拟',
        'module': 'argument_simulator',
        'options': {
            'style': ['绅士', '毒舌', '阴阳', '碾压']
        }
    }
}


def main(request, tool_name=None):
    """获取工具询价"""
    if request.method == 'OPTIONS':
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type"
            },
            "body": ""
        }
    
    if tool_name not in TOOL_PRICING:
        return {
            "statusCode": 404,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({
                'success': False,
                'error': f'未知工具: {tool_name}',
                'available_tools': list(TOOL_PRICING.keys())
            }, ensure_ascii=False)
        }
    
    tool_info = TOOL_PRICING[tool_name]
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            'success': True,
            'tool': tool_name,
            'price': tool_info['price'],
            'currency': 'CNY',
            'unit': tool_info['unit'],
            'description': tool_info['description'],
            'options': tool_info.get('options', {})
        }, ensure_ascii=False)
    }
