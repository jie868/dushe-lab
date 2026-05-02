"""
Vercel Serverless Function - 用户接口
支持登录和获取用户信息
使用Cookie/LocalStorage实现无状态用户管理
"""

import json
import time
import hashlib

# 默认免费次数
FREE_USES = 3


def main(request):
    """用户接口"""
    if request.method == 'OPTIONS':
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type, X-Openid"
            },
            "body": ""
        }
    
    try:
        data = request.get_json() if request.body else {}
    except:
        data = {}
    
    # GET请求 - 获取用户信息
    if request.method == 'GET':
        headers = dict(request.headers)
        openid = headers.get('x-openid', '')
        
        if not openid:
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"free_uses": FREE_USES, "note": "请登录获取完整功能"})
            }
        
        # 生成用户标识
        user_id = hashlib.md5(openid.encode()).hexdigest()[:16]
        
        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({
                "id": user_id,
                "openid": openid[:8] + "...",
                "free_uses": FREE_USES,
                "monthly_active": False
            }, ensure_ascii=False)
        }
    
    # POST请求 - 登录/创建用户
    code = data.get('code', '')  # 微信授权code
    user_openid = data.get('openid', '')
    
    if code:
        # 通过微信授权code获取openid（实际需要调用微信接口）
        openid = hashlib.md5(f"user_{code}_{time.time()}".encode()).hexdigest()[:16]
    elif user_openid:
        openid = user_openid
    else:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "缺少用户标识"}, ensure_ascii=False)
        }
    
    # 生成用户ID
    user_id = hashlib.md5(openid.encode()).hexdigest()[:16]
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            "id": user_id,
            "openid": openid[:8] + "...",
            "free_uses": FREE_USES,
            "monthly_active": False,
            "message": "登录成功"
        }, ensure_ascii=False)
    }
