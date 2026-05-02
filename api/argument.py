"""
Vercel Serverless Function - 吵架模拟器
"""

import json
from utils import call_ai_api, get_prompt, get_openid_from_request, FREE_USES


def main(request):
    """吵架模拟器"""
    if request.method == 'OPTIONS':
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "POST, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type, X-Openid"
            },
            "body": ""
        }
    
    if request.method != 'POST':
        return {
            "statusCode": 405,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "只支持POST请求"}, ensure_ascii=False)
        }
    
    try:
        data = request.get_json() if request.body else {}
    except:
        data = {}
    
    # 获取用户标识
    headers = dict(request.headers)
    openid = get_openid_from_request(headers, data)
    
    if not openid:
        return {
            "statusCode": 401,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "请先登录"}, ensure_ascii=False)
        }
    
    # 获取参数
    content = data.get('content', '').strip()
    style = data.get('style', 'toxic')
    
    # 参数验证
    if not content:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "请输入对方说的话"}, ensure_ascii=False)
        }
    
    if len(content) < 5:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "对方说什么？"}, ensure_ascii=False)
        }
    
    # 构建提示词
    style_names = {
        'gentleman': '绅士反击',
        'toxic': '毒舌反击',
        'yin': '阴阳反击',
        'overwhelm': '碾压反击'
    }
    user_prompt = f"""对方说：{content}

请生成{style_names.get(style, '毒舌反击')}风格的反击话术，3-5句。"""
    
    system_prompt = get_prompt('argument_simulator', style=style)
    
    # 调用AI
    result = call_ai_api(user_prompt, system_prompt)
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            "result": result,
            "uses_left": FREE_USES - 1
        }, ensure_ascii=False)
    }
