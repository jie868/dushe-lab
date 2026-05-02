"""
Vercel Serverless Function - API v1 健康检查
"""

import json


def main(request):
    """健康检查接口"""
    if request.method == 'OPTIONS':
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type, X-API-Key"
            },
            "body": ""
        }
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            'status': 'ok',
            'service': '毒舌研究所 API',
            'version': '1.0.0',
            'tools': ['chat-analyzer', 'ex-judge', 'wake-up-call', 'workplace-translator', 'argue-simulator']
        }, ensure_ascii=False)
    }
