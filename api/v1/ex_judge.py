"""
Vercel Serverless Function - API v1 前任审判官
"""

import json
import os

from utils import call_ai_api, get_prompt

PRICING = {'price': 0.05, 'module': 'ex_analyzer'}


def main(request):
    """前任审判官 API"""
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
    
    # 验证API Key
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
    style_map = {'温和': 'mild', '标准': 'normal', '严酷': 'harsh'}
    style = style_map.get(data.get('options', {}).get('trial_style', '标准'), 'normal')
    
    if not content:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '请描述前任的言行'}, ensure_ascii=False)
        }
    
    if len(content) < 10:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '描述太短了，多说点让我审判'}, ensure_ascii=False)
        }
    
    user_prompt = f"""【待审判案件】
前任的言行如下：

{content}

请以情感法庭审判官的身份，对以上言行进行审判，生成正式判决书。"""
    
    system_prompt = get_prompt('ex_analyzer', style=style)
    result = call_ai_api(user_prompt, system_prompt)
    tokens = len(content) + len(result)
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            'success': True,
            'tool': 'ex-judge',
            'result': result,
            'usage': {'tokens': tokens, 'cost': PRICING['price']}
        }, ensure_ascii=False)
    }
