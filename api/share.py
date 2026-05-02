"""
Vercel Serverless Function - 分享奖励
"""

import json
from utils import get_openid_from_request, FREE_USES


def main(request):
    """分享奖励"""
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
    
    platform = data.get('platform', 'unknown')
    
    # 注意：Vercel无状态环境下，分享奖励需要配合前端实现
    # 后端只返回成功信息，实际奖励由前端Cookie/LocalStorage管理
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            "message": "分享成功，解锁1次免费使用",
            "uses_left": FREE_USES + 1  # 实际应由前端状态管理
        }, ensure_ascii=False)
    }
