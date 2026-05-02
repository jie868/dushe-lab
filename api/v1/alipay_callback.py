"""
Vercel Serverless Function - API v1 支付宝回调
"""

import json
import os


def main(request):
    """支付宝回调接口"""
    if request.method == 'OPTIONS':
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "POST, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type"
            },
            "body": ""
        }
    
    try:
        data = request.get_json() if request.body else {}
    except:
        data = {}
    
    # 验证签名（预留，实际需要支付宝公钥验签）
    # 这里简化处理，生产环境需要完整的签名验证
    alipay_public_key = os.environ.get('ALIPAY_PUBLIC_KEY', '')
    
    if not alipay_public_key:
        # 无配置时记录日志但不阻止
        pass
    
    # 处理回调
    order_id = data.get('out_trade_no') or data.get('order_id')
    trade_status = data.get('trade_status', '')
    
    if not order_id:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({'success': False, 'error': '缺少订单号'}, ensure_ascii=False)
        }
    
    # 更新订单状态（需要数据库支持）
    if trade_status in ('TRADE_SUCCESS', 'TRADE_FINISHED'):
        # 订单支付成功逻辑
        pass
    elif trade_status == 'TRADE_CLOSED':
        # 订单关闭逻辑
        pass
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({'success': True})
    }
