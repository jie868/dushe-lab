"""
Vercel Serverless Function - 职场话术翻译器
"""

import json
from utils import call_ai_api, get_prompt, get_openid_from_request, FREE_USES


def main(request):
    """职场话术翻译器"""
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
    mode = data.get('mode', 'forward')
    
    # 参数验证
    if not content:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "请输入要翻译的内容"}, ensure_ascii=False)
        }
    
    if len(content) < 5:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "输入太短了"}, ensure_ascii=False)
        }
    
    # 构建提示词
    if mode == 'backward':
        user_prompt = f"""用户想表达：{content}

请把这句话翻译成高情商的职场表达方式。"""
    else:
        user_prompt = f"""请翻译以下职场黑话的真实含义：

{content}

按格式输出翻译结果。"""
    
    system_prompt = get_prompt('workplace_translator')
    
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
