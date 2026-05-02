"""
Vercel Serverless Function - API v1 骂醒热线
"""

import json
import os

from utils import call_ai_api, get_prompt

PRICING = {'price': 0.03, 'module': 'wake_up'}


def main(request):
    """骂醒热线 API"""
    if request.method == 'OPTIONS':
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "POST, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type, X-API-Key"
            },
            "body": ""
        }
    
    headers = dict(request.headers)
    api_key = headers.get('x-api-key', '')
    valid_key = os.environ.get('API_KEY', '')
    
    if valid_key and api_key != valid_key:
        return {
            "statusCode": 401,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '无效的API Key'}, ensure_ascii=False)
        }
    
    try:
        data = request.get_json() if request.body else {}
    except:
        data = {}
    
    content = data.get('input', '').strip()
    level_map = {'温柔': 'gentle', '毒舌': 'normal', '极限': 'extreme'}
    level = level_map.get(data.get('options', {}).get('intensity', '毒舌'), 'normal')
    
    if not content:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '请描述你的情况'}, ensure_ascii=False)
        }
    
    if len(content) < 10:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '说清楚点，让我知道你纠结什么'}, ensure_ascii=False)
        }
    
    level_desc = {'gentle': '温柔骂', 'normal': '毒舌骂', 'extreme': '极限骂'}
    user_prompt = f"""用户的情况：
{content}

请以{level_desc.get(level, '毒舌骂')}的方式，把这个执迷不悟的人骂醒！"""
    
    system_prompt = get_prompt('wake_up', level=level)
    result = call_ai_api(user_prompt, system_prompt)
    tokens = len(content) + len(result)
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            'success': True,
            'tool': 'wake-up-call',
            'result': result,
            'usage': {'tokens': tokens, 'cost': PRICING['price']}
        }, ensure_ascii=False)
    }
