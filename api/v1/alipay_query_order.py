"""
Vercel Serverless Function - API v1 支付宝订单查询
"""

import json
import time
import os


# 共享订单存储（需要在外部管理）
# 注意：Vercel Serverless函数无共享内存，需要接入数据库
orders = {}


def main(request, order_id=None):
    """查询订单状态"""
    if request.method == 'OPTIONS':
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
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
    
    if not order_id:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '缺少订单号'}, ensure_ascii=False)
        }
    
    order = orders.get(order_id)
    
    if not order:
        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({
                'success': True,
                'order_id': order_id,
                'status': 'not_found',
                'note': '订单可能已过期，请重新创建'
            }, ensure_ascii=False)
        }
    
    # 检查是否过期（30分钟）
    status = order['status']
    if status == 'pending' and time.time() - order['created_at'] > 1800:
        status = 'expired'
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            'success': True,
            'order_id': order_id,
            'status': status
        }, ensure_ascii=False)
    }
