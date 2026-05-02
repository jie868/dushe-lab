"""
Vercel Serverless Function - 骂醒热线
"""

import json
from utils import call_ai_api, get_prompt, get_openid_from_request, FREE_USES


def main(request):
    """骂醒热线"""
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
    situation = data.get('content', '').strip()
    level = data.get('level', 'normal')
    
    # 参数验证
    if not situation:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "请描述你的情况"}, ensure_ascii=False)
        }
    
    if len(situation) < 10:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "说清楚点，让我知道你纠结什么"}, ensure_ascii=False)
        }
    
    # 构建提示词
    level_desc = {'gentle': '温柔骂', 'normal': '毒舌骂', 'extreme': '极限骂'}
    user_prompt = f"""用户的情况：
{situation}

请以{level_desc.get(level, '毒舌骂')}的方式，把这个执迷不悟的人骂醒！"""
    
    system_prompt = get_prompt('wake_up', level=level)
    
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
