"""
Vercel Serverless Function - API v1 吵架模拟器
"""

import json
import os

from utils import call_ai_api, get_prompt

PRICING = {'price': 0.05, 'module': 'argument_simulator'}


def main(request):
    """吵架模拟器 API"""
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
    style_map = {'绅士': 'gentleman', '毒舌': 'toxic', '阴阳': 'yin', '碾压': 'overwhelm'}
    style = style_map.get(data.get('options', {}).get('style', '毒舌'), 'toxic')
    
    if not content:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '请输入对方说的话'}, ensure_ascii=False)
        }
    
    if len(content) < 5:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '对方说什么？'}, ensure_ascii=False)
        }
    
    style_names = {'gentleman': '绅士反击', 'toxic': '毒舌反击', 'yin': '阴阳反击', 'overwhelm': '碾压反击'}
    user_prompt = f"""对方说：{content}

请生成{style_names.get(style, '毒舌反击')}风格的反击话术，3-5句。"""
    
    system_prompt = get_prompt('argument_simulator', style=style)
    result = call_ai_api(user_prompt, system_prompt)
    tokens = len(content) + len(result)
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            'success': True,
            'tool': 'argue-simulator',
            'result': result,
            'usage': {'tokens': tokens, 'cost': PRICING['price']}
        }, ensure_ascii=False)
    }
