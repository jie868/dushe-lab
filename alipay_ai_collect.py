"""
毒舌研究所 - 支付宝AI收接入模块
为AI智能体提供支付能力

支付宝AI收流程：
1. AI智能体询价 → 获取工具定价
2. 智能体向用户展示价格 → 用户确认
3. 用户授权支付 → 支付宝生成payment_token
4. 智能体调用API（带payment_token）→ 服务端验证支付
5. 返回结果给智能体 → 支付宝定期结算

注意：当前版本为预留接口框架，支付宝AI收SDK正式发布后替换实际实现
"""
import os
import time
import uuid
import hashlib
import hmac
import logging
from typing import Optional, Dict, Any

# 日志配置
logger = logging.getLogger(__name__)


class AlipayAICollect:
    """
    支付宝AI收接入类
    
    该类封装了支付宝AI收的核心功能：
    - 订单创建
    - 支付验证
    - 回调处理
    - 结算确认
    
    集成说明：
    1. 配置环境变量 ALIPAY_APP_ID, ALIPAY_PRIVATE_KEY, ALIPAY_PUBLIC_KEY
    2. 支付宝AI收SDK正式发布后，替换各方法的实际实现
    3. 当前为模拟实现，用于开发和测试
    """
    
    def __init__(self):
        """初始化支付宝AI收模块"""
        # 从环境变量读取配置
        self.app_id = os.environ.get('ALIPAY_APP_ID', '')
        self.private_key = os.environ.get('ALIPAY_PRIVATE_KEY', '')
        self.alipay_public_key = os.environ.get('ALIPAY_PUBLIC_KEY', '')
        
        # 沙箱模式（开发测试用）
        self.sandbox = os.environ.get('ALIPAY_SANDBOX', 'true').lower() == 'true'
        
        # 内存订单存储（生产环境应使用数据库）
        self._orders = {}
        
        # SDK状态
        self.sdk_ready = bool(self.app_id and self.private_key and self.alipay_public_key)
        
        if not self.sdk_ready:
            logger.warning("[Alipay] AI收配置不完整，启用模拟模式")
            logger.warning("[Alipay] 请设置环境变量: ALIPAY_APP_ID, ALIPAY_PRIVATE_KEY, ALIPAY_PUBLIC_KEY")
    
    def _generate_order_id(self) -> str:
        """生成订单ID"""
        return f"DS{int(time.time() * 1000)}{uuid.uuid4().hex[:8]}"
    
    def _generate_payment_token(self) -> str:
        """生成支付令牌"""
        return f"PT{uuid.uuid4().hex}"
    
    def _sign_data(self, data: Dict[str, Any]) -> str:
        """
        生成签名（RSA2）
        
        Args:
            data: 待签名数据
        
        Returns:
            签名字符串
        """
        if not self.private_key:
            # 模拟模式：返回简单的MD5签名
            sorted_data = ''.join(sorted([f"{k}={v}" for k, v in data.items()]))
            return hashlib.md5(sorted_data.encode()).hexdigest()
        
        # TODO: 支付宝SDK正式发布后使用真实签名
        # from alipay.sdk import AlipayConfig, AlipayCertClient
        # ...
        
        sorted_data = ''.join(sorted([f"{k}={v}" for k, v in data.items()]))
        return hashlib.md5(sorted_data.encode()).hexdigest()
    
    def _verify_sign(self, data: Dict[str, Any], sign: str) -> bool:
        """
        验证签名
        
        Args:
            data: 原始数据
            sign: 待验证签名
        
        Returns:
            是否验证通过
        """
        if not self.alipay_public_key:
            # 模拟模式：简单验证
            expected_sign = self._sign_data(data)
            return hmac.compare_digest(sign, expected_sign)
        
        # TODO: 支付宝SDK正式发布后使用真实签名验证
        # ...
        
        expected_sign = self._sign_data(data)
        return hmac.compare_digest(sign, expected_sign)
    
    def create_order(self, tool_name: str, price: float, user_id: str = None) -> Dict[str, Any]:
        """
        创建支付订单
        
        AI智能体在用户确认付费后调用此方法创建订单，
        获取payment_token用于后续API调用授权。
        
        Args:
            tool_name: 工具名称（如 chat-analyzer）
            price: 价格（元）
            user_id: 用户标识（可选）
        
        Returns:
            订单信息字典，包含：
            - order_id: 订单号
            - payment_token: 支付令牌（用于调用API）
            - qr_code: 支付二维码URL（沙箱模式）
            - amount: 金额
            - status: 订单状态
        
        Example:
            >>> alipay = AlipayAICollect()
            >>> order = alipay.create_order('chat-analyzer', 0.05, 'user_123')
            >>> print(order['payment_token'])
            PTabc123...
        """
        order_id = self._generate_order_id()
        payment_token = self._generate_payment_token()
        
        order = {
            'order_id': order_id,
            'payment_token': payment_token,
            'tool_name': tool_name,
            'price': price,
            'user_id': user_id,
            'status': 'pending',  # pending, paid, expired, cancelled
            'created_at': time.time(),
            'paid_at': None
        }
        
        self._orders[order_id] = order
        self._orders[payment_token] = order
        
        logger.info(f"[Alipay] 创建订单: {order_id}, tool={tool_name}, price={price}")
        
        # 沙箱模式下生成模拟二维码
        qr_code = None
        if self.sandbox:
            qr_code = f"https://qr.alipay.com/sandbox/mock/{order_id}"
        
        return {
            'order_id': order_id,
            'payment_token': payment_token,
            'qr_code': qr_code,
            'amount': price,
            'currency': 'CNY',
            'status': 'pending'
        }
    
    def verify_payment(self, payment_token: str) -> Optional[Dict[str, Any]]:
        """
        验证支付状态
        
        API服务端在接收到AI智能体调用时，使用payment_token验证支付状态。
        这是AI收的核心前置验证步骤。
        
        Args:
            payment_token: 支付令牌（从请求头 X-Alipay-Token 获取）
        
        Returns:
            支付信息字典，验证失败返回None
        
        Example:
            >>> # API服务端收到请求时
            >>> payment_token = request.headers.get('X-Alipay-Token')
            >>> payment_info = alipay.verify_payment(payment_token)
            >>> if payment_info:
            ...     # 支付已确认，执行API调用
            ...     result = call_tool_api(payment_info['tool_name'])
            ... else:
            ...     return error("支付未确认")
        """
        if not payment_token:
            return None
        
        order = self._orders.get(payment_token)
        
        if not order:
            logger.warning(f"[Alipay] 支付令牌不存在: {payment_token[:20]}...")
            return None
        
        if order['status'] != 'paid':
            logger.warning(f"[Alipay] 订单未支付: {order['order_id']}, status={order['status']}")
            return None
        
        logger.info(f"[Alipay] 支付验证通过: {order['order_id']}")
        
        return {
            'order_id': order['order_id'],
            'tool_name': order['tool_name'],
            'price': order['price'],
            'user_id': order['user_id'],
            'paid_at': order['paid_at']
        }
    
    def query_order(self, order_id: str) -> str:
        """
        查询订单状态
        
        Args:
            order_id: 订单号
        
        Returns:
            订单状态：pending, paid, expired, cancelled
        """
        order = self._orders.get(order_id)
        
        if not order:
            return 'not_found'
        
        # 检查是否过期（30分钟）
        if order['status'] == 'pending':
            if time.time() - order['created_at'] > 1800:
                order['status'] = 'expired'
        
        return order['status']
    
    def confirm_payment(self, order_id: str) -> bool:
        """
        确认支付（模拟用户支付回调）
        
        实际使用时由支付宝回调触发，这里提供模拟支付功能用于测试。
        
        Args:
            order_id: 订单号
        
        Returns:
            是否确认成功
        """
        order = self._orders.get(order_id)
        
        if not order:
            logger.warning(f"[Alipay] 确认支付失败，订单不存在: {order_id}")
            return False
        
        if order['status'] != 'pending':
            logger.warning(f"[Alipay] 确认支付失败，订单状态异常: {order_id}, status={order['status']}")
            return False
        
        order['status'] = 'paid'
        order['paid_at'] = time.time()
        
        logger.info(f"[Alipay] 支付确认成功: {order_id}")
        
        return True
    
    def verify_callback(self, callback_data: Dict[str, Any]) -> bool:
        """
        验证支付宝回调签名
        
        支付宝通知服务调用此接口验证回调的真实性。
        
        Args:
            callback_data: 回调数据（包含sign字段）
        
        Returns:
            是否验证通过
        """
        sign = callback_data.get('sign', '')
        
        # 提取待签名数据（除去sign字段）
        sign_data = {k: v for k, v in callback_data.items() if k != 'sign'}
        
        return self._verify_sign(sign_data, sign)
    
    def handle_callback(self, callback_data: Dict[str, Any]) -> bool:
        """
        处理支付宝回调
        
        支付宝支付完成后回调此接口，更新订单状态。
        
        Args:
            callback_data: 支付宝回调数据
        
        Returns:
            是否处理成功
        """
        order_id = callback_data.get('out_trade_no') or callback_data.get('order_id')
        trade_status = callback_data.get('trade_status', '')
        
        if not order_id:
            logger.error("[Alipay] 回调缺少订单号")
            return False
        
        order = self._orders.get(order_id)
        
        if not order:
            logger.error(f"[Alipay] 回调订单不存在: {order_id}")
            return False
        
        # 处理不同交易状态
        if trade_status in ('TRADE_SUCCESS', 'TRADE_FINISHED'):
            order['status'] = 'paid'
            order['paid_at'] = time.time()
            logger.info(f"[Alipay] 支付成功回调: {order_id}")
        elif trade_status == 'TRADE_CLOSED':
            order['status'] = 'cancelled'
            logger.info(f"[Alipay] 订单关闭回调: {order_id}")
        
        return True
    
    def refund(self, order_id: str, reason: str = '') -> bool:
        """
        申请退款
        
        Args:
            order_id: 订单号
            reason: 退款原因
        
        Returns:
            是否申请成功
        """
        order = self._orders.get(order_id)
        
        if not order:
            logger.error(f"[Alipay] 退款失败，订单不存在: {order_id}")
            return False
        
        if order['status'] != 'paid':
            logger.error(f"[Alipay] 退款失败，订单未支付: {order_id}")
            return False
        
        # TODO: 调用支付宝退款接口
        # ...
        
        order['status'] = 'refunded'
        logger.info(f"[Alipay] 退款成功: {order_id}, reason={reason}")
        
        return True
    
    def get_settlement_report(self, start_date: str, end_date: str) -> Dict[str, Any]:
        """
        获取结算报表
        
        用于查看收入明细和对账。
        
        Args:
            start_date: 开始日期（YYYY-MM-DD）
            end_date: 结束日期（YYYY-MM-DD）
        
        Returns:
            结算报表数据
        """
        # TODO: 调用支付宝结算接口获取真实数据
        # ...
        
        # 模拟数据
        total_amount = sum(
            order['price'] for order in self._orders.values()
            if order['status'] == 'paid'
        )
        
        total_count = sum(
            1 for order in self._orders.values()
            if order['status'] == 'paid'
        )
        
        return {
            'start_date': start_date,
            'end_date': end_date,
            'total_orders': total_count,
            'total_amount': total_amount,
            'currency': 'CNY',
            'orders': [
                {
                    'order_id': order['order_id'],
                    'tool_name': order['tool_name'],
                    'amount': order['price'],
                    'status': order['status'],
                    'created_at': order['created_at'],
                    'paid_at': order['paid_at']
                }
                for order in self._orders.values()
                if order['status'] == 'paid'
            ]
        }
    
    def get_tool_price(self, tool_name: str) -> Optional[float]:
        """
        获取工具定价
        
        用于AI智能体询价。
        
        Args:
            tool_name: 工具名称
        
        Returns:
            价格（元），工具不存在返回None
        """
        pricing = {
            'chat-analyzer': 0.05,
            'ex-judge': 0.05,
            'wake-up-call': 0.03,
            'workplace-translator': 0.03,
            'argue-simulator': 0.05
        }
        
        return pricing.get(tool_name)


# ============ SDK集成占位符 ============
# 
# 支付宝AI收SDK正式发布后，按以下方式集成：
#
# from alipay.aicenter import AlipayAICenter
#
# class AlipayAICollect:
#     def __init__(self):
#         self.client = AlipayAICenter(
#             app_id=os.environ.get('ALIPAY_APP_ID'),
#             private_key=os.environ.get('ALIPAY_PRIVATE_KEY'),
#             alipay_public_key=os.environ.get('ALIPAY_PUBLIC_KEY'),
#         )
#
#     def create_order(self, tool_name: str, price: float, user_id: str = None):
#         return self.client.create_ai_order(
#             product_code=tool_name,
#             amount=price,
#             buyer_id=user_id
#         )
#
#     def verify_payment(self, payment_token: str):
#         return self.client.verify_payment_token(payment_token)
#
#     def handle_callback(self, callback_data: Dict[str, Any]):
#         return self.client.process_payment_notify(callback_data)
#
# ============ SDK集成占位符结束 ============


# 导出便捷函数
def create_ai_order(tool_name: str, price: float, user_id: str = None) -> Dict[str, Any]:
    """
    创建AI收订单的便捷函数
    
    用法:
        order = create_ai_order('chat-analyzer', 0.05, 'user_123')
    """
    collector = AlipayAICollect()
    return collector.create_order(tool_name, price, user_id)


def verify_ai_payment(payment_token: str) -> Optional[Dict[str, Any]]:
    """
    验证AI收支付的便捷函数
    
    用法:
        info = verify_ai_payment('PTabc123...')
        if info:
            print(f"已支付 {info['price']} 元")
    """
    collector = AlipayAICollect()
    return collector.verify_payment(payment_token)
