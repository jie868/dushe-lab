"""
Vercel Serverless Function - API v1 聊天记录鉴定师
"""

import json
import os

from utils import call_ai_api, get_prompt

# 工具定价
PRICING = {
    'price': 0.05,
    'module': 'chat_analyzer'
}


def main(request):
    """聊天记录鉴定师 API"""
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
    relationship = data.get('options', {}).get('relationship_type', '朋友')
    
    if not content:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '请输入聊天记录'}, ensure_ascii=False)
        }
    
    if len(content) < 10:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '聊天记录太短了，至少输入10个字'}, ensure_ascii=False)
        }
    
    # 构建提示词
    user_prompt = f"""请分析以下聊天记录（关系：{relationship}）：

{content}

请按照你设定的格式进行鉴定分析。"""
    
    system_prompt = get_prompt('chat_analyzer', relationship=relationship)
    
    # 调用AI
    result = call_ai_api(user_prompt, system_prompt)
    
    # 估算token
    tokens = len(content) + len(result)
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            'success': True,
            'tool': 'chat-analyzer',
            'result': result,
            'usage': {
                'tokens': tokens,
                'cost': PRICING['price']
            }
        }, ensure_ascii=False)
    }
