"""
Vercel Serverless Function - 聊天记录鉴定师
"""

import json
import time
import hashlib

# 导入工具函数
from utils import call_ai_api, get_prompt, get_openid_from_request, FREE_USES


def main(request):
    """聊天记录鉴定师"""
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
    chat_content = data.get('content', '').strip()
    relationship = data.get('relationship', '朋友')
    
    # 参数验证
    if not chat_content:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "请输入聊天记录"}, ensure_ascii=False)
        }
    
    if len(chat_content) < 10:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "聊天记录太短了，至少输入10个字"}, ensure_ascii=False)
        }
    
    # 构建提示词
    user_prompt = f"""请分析以下聊天记录（关系：{relationship}）：

{chat_content}

请按照你设定的格式进行鉴定分析。"""
    
    system_prompt = get_prompt('chat_analyzer', relationship=relationship)
    
    # 调用AI
    result = call_ai_api(user_prompt, system_prompt)
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            "result": result,
            "uses_left": FREE_USES - 1  # 简化处理，实际应从状态存储获取
        }, ensure_ascii=False)
    }
