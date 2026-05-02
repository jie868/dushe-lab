"""
Vercel Serverless Function - API v1 支付宝AI收订单
"""

import json
import time
import uuid
import os


# 支付宝配置（从环境变量获取）
ALIPAY_APP_ID = os.environ.get('ALIPAY_APP_ID', '')
ALIPAY_SANDBOX = os.environ.get('ALIPAY_SANDBOX', 'true').lower() == 'true'

# 工具定价
TOOL_PRICING = {
    'chat-analyzer': {'price': 0.05},
    'ex-judge': {'price': 0.05},
    'wake-up-call': {'price': 0.03},
    'workplace-translator': {'price': 0.03},
    'argue-simulator': {'price': 0.05}
}

# 内存订单存储（Vercel无状态，重启会丢失）
# 生产环境建议接入Turso/PlanetScale等免费数据库
orders = {}


def generate_order_id():
    """生成订单ID"""
    return f"DS{int(time.time() * 1000)}{uuid.uuid4().hex[:8]}"


def generate_payment_token():
    """生成支付令牌"""
    return f"PT{uuid.uuid4().hex}"


def main(request):
    """创建支付宝AI收订单"""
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
    
    tool_name = data.get('tool')
    user_id = data.get('user_id')
    
    if not tool_name or tool_name not in TOOL_PRICING:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '无效的工具名称'}, ensure_ascii=False)
        }
    
    pricing = TOOL_PRICING[tool_name]
    order_id = generate_order_id()
    payment_token = generate_payment_token()
    
    order = {
        'order_id': order_id,
        'payment_token': payment_token,
        'tool_name': tool_name,
        'price': pricing['price'],
        'user_id': user_id,
        'status': 'pending',
        'created_at': time.time()
    }
    
    orders[order_id] = order
    orders[payment_token] = order
    
    # 生成沙箱二维码（仅沙箱模式）
    qr_code = None
    if ALIPAY_SANDBOX:
        qr_code = f"https://qr.alipay.com/sandbox/mock/{order_id}"
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({
            'success': True,
            'order_id': order_id,
            'payment_token': payment_token,
            'qr_code': qr_code,
            'amount': pricing['price'],
            'currency': 'CNY',
            'note': '请完成支付后使用payment_token调用API'
        }, ensure_ascii=False)
    }
