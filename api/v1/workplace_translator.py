"""
Vercel Serverless Function - API v1 职场翻译器
"""

import json
import os

from utils import call_ai_api, get_prompt

PRICING = {'price': 0.03, 'module': 'workplace_translator'}


def main(request):
    """职场翻译器 API"""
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
    mode = data.get('options', {}).get('mode', 'decode')
    
    if not content:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '请输入要翻译的内容'}, ensure_ascii=False)
        }
    
    if len(content) < 5:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '输入太短了'}, ensure_ascii=False)
        }
    
    if mode == 'encode':
        user_prompt = f"""用户想表达：{content}

请把这句话翻译成高情商的职场表达方式。"""
    else:
        user_prompt = f"""请翻译以下职场黑话的真实含义：

{content}

按格式输出翻译结果。"""
    
    system_prompt = get_prompt('workplace_translator')
    result = call_ai_api(user_prompt, system_prompt)
    tokens = len(content) + len(result)
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            'success': True,
            'tool': 'workplace-translator',
            'result': result,
            'usage': {'tokens': tokens, 'cost': PRICING['price']}
        }, ensure_ascii=False)
    }
