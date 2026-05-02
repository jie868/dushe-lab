"""
Vercel Serverless Function - 前任审判官
"""

import json
from utils import call_ai_api, get_prompt, get_openid_from_request, FREE_USES


def main(request):
    """前任审判官"""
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
    ex_behavior = data.get('content', '').strip()
    style = data.get('style', 'normal')
    
    # 参数验证
    if not ex_behavior:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "请描述前任的言行"}, ensure_ascii=False)
        }
    
    if len(ex_behavior) < 10:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "描述太短了，多说点让我审判"}, ensure_ascii=False)
        }
    
    # 构建提示词
    user_prompt = f"""【待审判案件】
前任的言行如下：

{ex_behavior}

请以情感法庭审判官的身份，对以上言行进行审判，生成正式判决书。"""
    
    system_prompt = get_prompt('ex_analyzer', style=style)
    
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
