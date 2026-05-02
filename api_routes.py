"""
毒舌研究所 - API路由定义
为AI智能体提供标准REST API接口
"""
import time
import secrets
import logging
from functools import wraps
from flask import Blueprint, request, jsonify

from config import (
    DEEPSEEK_API_KEY, DEEPSEEK_API_URL, DEEPSEEK_MODEL,
    OPENAI_API_KEY, OPENAI_API_URL, OPENAI_MODEL,
    CURRENT_API, DATABASE_PATH
)
from models import (
    init_db, get_or_create_user, use_credit, record_usage,
    create_api_key, verify_api_key, get_all_api_keys,
    delete_api_key, get_api_key_stats, increment_api_key_usage
)
from prompts import get_prompt
from alipay_ai_collect import AlipayAICollect

# 日志配置
logger = logging.getLogger(__name__)

# 创建蓝图
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

# 支付宝AI收实例
alipay_collect = AlipayAICollect()

# 内存限流字典（单机部署）
rate_limit_store = {}

# ============ 工具定价配置 ============
TOOL_PRICING = {
    'chat-analyzer': {
        'price': 0.05,
        'unit': '次',
        'description': '聊天记录鉴定师-一次分析',
        'module': 'chat_analyzer',
        'options': {
            'relationship_type': ['暧昧', '恋爱', '已婚', '朋友']
        }
    },
    'ex-judge': {
        'price': 0.05,
        'unit': '次',
        'description': '前任审判官-一次审判',
        'module': 'ex_analyzer',
        'options': {
            'trial_style': ['温和', '标准', '严酷']
        }
    },
    'wake-up-call': {
        'price': 0.03,
        'unit': '次',
        'description': '骂醒热线-一次唤醒',
        'module': 'wake_up',
        'options': {
            'intensity': ['温柔', '毒舌', '极限']
        }
    },
    'workplace-translator': {
        'price': 0.03,
        'unit': '次',
        'description': '职场翻译器-一次翻译',
        'module': 'workplace_translator',
        'options': {
            'mode': ['decode', 'encode']
        }
    },
    'argue-simulator': {
        'price': 0.05,
        'unit': '次',
        'description': '吵架模拟器-一次模拟',
        'module': 'argument_simulator',
        'options': {
            'style': ['绅士', '毒舌', '阴阳', '碾压']
        }
    }
}

# 速率限制配置
RATE_LIMIT = 30  # 每分钟最多30次
RATE_WINDOW = 60  # 时间窗口（秒）


# ============ 中间件函数 ============

def check_api_key(f):
    """
    API Key认证装饰器
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        
        if not api_key:
            return jsonify({
                'success': False,
                'error': '缺少API Key，请使用 X-API-Key 请求头'
            }), 401
        
        # 验证API Key
        key_info = verify_api_key(api_key)
        if not key_info:
            return jsonify({
                'success': False,
                'error': '无效的API Key'
            }), 401
        
        # 检查限流
        now = time.time()
        if api_key not in rate_limit_store:
            rate_limit_store[api_key] = {'count': 0, 'window_start': now}
        
        limit_data = rate_limit_store[api_key]
        
        # 如果超过时间窗口，重置计数
        if now - limit_data['window_start'] >= RATE_WINDOW:
            limit_data['count'] = 0
            limit_data['window_start'] = now
        
        if limit_data['count'] >= RATE_LIMIT:
            return jsonify({
                'success': False,
                'error': f'请求过于频繁，请稍后再试（限制{RATE_LIMIT}次/分钟）'
            }), 429
        
        # 增加计数
        limit_data['count'] += 1
        
        # 记录到请求上下文
        request.api_key_info = key_info
        
        return f(*args, **kwargs)
    
    return decorated


def check_alipay_payment(f):
    """
    支付宝AI收支付验证装饰器
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        # 检查是否有支付宝AI收的支付凭证
        payment_token = request.headers.get('X-Alipay-Token')
        
        if payment_token:
            # 验证支付状态
            payment_info = alipay_collect.verify_payment(payment_token)
            if not payment_info:
                return jsonify({
                    'success': False,
                    'error': '支付验证失败，请确认支付状态'
                }), 402
            
            # 记录支付信息到请求上下文
            request.payment_info = payment_info
        
        return f(*args, **kwargs)
    
    return decorated


# ============ AI调用函数 ============

def call_ai_api(prompt: str, system_prompt: str = "") -> tuple:
    """
    调用AI API生成内容
    
    Args:
        prompt: 用户输入的提示
        system_prompt: 系统提示（可选）
    
    Returns:
        (result, usage_info) - 结果和用量信息
    """
    # 选择API配置
    if CURRENT_API == 0:
        api_key = DEEPSEEK_API_KEY
        api_url = DEEPSEEK_API_URL
        model = DEEPSEEK_API_KEY
    else:
        api_key = OPENAI_API_KEY
        api_url = OPENAI_API_URL
        model = OPENAI_MODEL
    
    if not api_key:
        return "⚠️ AI服务暂不可用，请联系管理员配置API Key", {'tokens': 0, 'error': 'no_api_key'}
    
    import requests
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.8,
        "max_tokens": 1500,
        "stream": False
    }
    
    try:
        response = requests.post(api_url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        content = result['choices'][0]['message']['content']
        
        # 估算token使用量（这里用字符数估算，实际以API返回为准）
        usage = result.get('usage', {})
        estimated_tokens = usage.get('total_tokens', len(prompt) + len(content))
        
        return content, {
            'tokens': estimated_tokens,
            'prompt_tokens': usage.get('prompt_tokens', 0),
            'completion_tokens': usage.get('completion_tokens', 0)
        }
    
    except requests.exceptions.Timeout:
        return "⏰ AI响应超时，请稍后重试", {'tokens': 0, 'error': 'timeout'}
    except requests.exceptions.RequestException as e:
        return f"❌ AI服务出错: {str(e)}", {'tokens': 0, 'error': 'request_error'}
    except (KeyError, IndexError):
        return "⚠️ AI返回格式异常，请稍后重试", {'tokens': 0, 'error': 'parse_error'}


# ============ 健康检查 ============

@api_bp.route('/health', methods=['GET'])
def health_check():
    """
    健康检查接口
    """
    return jsonify({
        'status': 'ok',
        'service': '毒舌研究所 API',
        'version': '1.0.0',
        'tools': list(TOOL_PRICING.keys())
    })


# ============ 询价接口（AI收必需） ============

@api_bp.route('/<tool_name>/quote', methods=['GET'])
def get_quote(tool_name: str):
    """
    获取工具询价
    AI智能体在调用前必须先询价确认价格
    """
    if tool_name not in TOOL_PRICING:
        return jsonify({
            'success': False,
            'error': f'未知工具: {tool_name}',
            'available_tools': list(TOOL_PRICING.keys())
        }), 404
    
    tool_info = TOOL_PRICING[tool_name]
    
    return jsonify({
        'success': True,
        'tool': tool_name,
        'price': tool_info['price'],
        'currency': 'CNY',
        'unit': tool_info['unit'],
        'description': tool_info['description'],
        'options': tool_info.get('options', {})
    })


# ============ 工具API接口 ============

@api_bp.route('/chat-analyzer', methods=['POST'])
@check_api_key
def chat_analyzer():
    """
    聊天记录鉴定师
    """
    data = request.get_json() or {}
    content = data.get('input', '').strip()
    relationship = data.get('options', {}).get('relationship_type', '朋友')
    user_id = data.get('user_id')
    
    # 参数验证
    if not content:
        return jsonify({
            'success': False,
            'error': '请输入聊天记录'
        }), 400
    
    if len(content) < 10:
        return jsonify({
            'success': False,
            'error': '聊天记录太短了，至少输入10个字'
        }), 400
    
    # 构建提示词
    user_prompt = f"""请分析以下聊天记录（关系：{relationship}）：

{content}

请按照你设定的格式进行鉴定分析。"""
    
    system_prompt = get_prompt('chat_analyzer', relationship=relationship)
    
    # 调用AI
    result, usage = call_ai_api(user_prompt, system_prompt)
    
    # 获取定价
    pricing = TOOL_PRICING['chat-analyzer']
    
    # 记录使用
    if user_id:
        user = get_or_create_user(f"api_user_{user_id}")
        record_usage(user['id'], 'chat_analyzer', content[:50], result)
    
    # 更新API Key使用统计
    if hasattr(request, 'api_key_info'):
        increment_api_key_usage(request.api_key_info['id'], usage.get('tokens', 0), pricing['price'])
    
    # 记录日志
    logger.info(f"[API] chat-analyzer called by {request.api_key_info.get('name', 'unknown')}, tokens={usage.get('tokens', 0)}, cost={pricing['price']}")
    
    return jsonify({
        'success': True,
        'tool': 'chat-analyzer',
        'result': result,
        'usage': {
            'tokens': usage.get('tokens', 0),
            'cost': pricing['price']
        }
    })


@api_bp.route('/ex-judge', methods=['POST'])
@check_api_key
def ex_judge():
    """
    前任审判官
    """
    data = request.get_json() or {}
    content = data.get('input', '').strip()
    style_map = {'温和': 'mild', '标准': 'normal', '严酷': 'harsh'}
    style = style_map.get(data.get('options', {}).get('trial_style', '标准'), 'normal')
    user_id = data.get('user_id')
    
    # 参数验证
    if not content:
        return jsonify({
            'success': False,
            'error': '请描述前任的言行'
        }), 400
    
    if len(content) < 10:
        return jsonify({
            'success': False,
            'error': '描述太短了，多说点让我审判'
        }), 400
    
    # 构建提示词
    user_prompt = f"""【待审判案件】
前任的言行如下：

{content}

请以情感法庭审判官的身份，对以上言行进行审判，生成正式判决书。"""
    
    system_prompt = get_prompt('ex_analyzer', style=style)
    
    # 调用AI
    result, usage = call_ai_api(user_prompt, system_prompt)
    
    # 获取定价
    pricing = TOOL_PRICING['ex-judge']
    
    # 记录使用
    if user_id:
        user = get_or_create_user(f"api_user_{user_id}")
        record_usage(user['id'], 'ex_analyzer', content[:50], result)
    
    # 更新API Key使用统计
    if hasattr(request, 'api_key_info'):
        increment_api_key_usage(request.api_key_info['id'], usage.get('tokens', 0), pricing['price'])
    
    # 记录日志
    logger.info(f"[API] ex-judge called by {request.api_key_info.get('name', 'unknown')}, tokens={usage.get('tokens', 0)}, cost={pricing['price']}")
    
    return jsonify({
        'success': True,
        'tool': 'ex-judge',
        'result': result,
        'usage': {
            'tokens': usage.get('tokens', 0),
            'cost': pricing['price']
        }
    })


@api_bp.route('/wake-up-call', methods=['POST'])
@check_api_key
def wake_up_call():
    """
    骂醒热线
    """
    data = request.get_json() or {}
    content = data.get('input', '').strip()
    level_map = {'温柔': 'gentle', '毒舌': 'normal', '极限': 'extreme'}
    level = level_map.get(data.get('options', {}).get('intensity', '毒舌'), 'normal')
    user_id = data.get('user_id')
    
    # 参数验证
    if not content:
        return jsonify({
            'success': False,
            'error': '请描述你的情况'
        }), 400
    
    if len(content) < 10:
        return jsonify({
            'success': False,
            'error': '说清楚点，让我知道你纠结什么'
        }), 400
    
    # 构建提示词
    level_desc = {'gentle': '温柔骂', 'normal': '毒舌骂', 'extreme': '极限骂'}
    user_prompt = f"""用户的情况：
{content}

请以{level_desc.get(level, '毒舌骂')}的方式，把这个执迷不悟的人骂醒！"""
    
    system_prompt = get_prompt('wake_up', level=level)
    
    # 调用AI
    result, usage = call_ai_api(user_prompt, system_prompt)
    
    # 获取定价
    pricing = TOOL_PRICING['wake-up-call']
    
    # 记录使用
    if user_id:
        user = get_or_create_user(f"api_user_{user_id}")
        record_usage(user['id'], 'wake_up', content[:50], result)
    
    # 更新API Key使用统计
    if hasattr(request, 'api_key_info'):
        increment_api_key_usage(request.api_key_info['id'], usage.get('tokens', 0), pricing['price'])
    
    # 记录日志
    logger.info(f"[API] wake-up-call called by {request.api_key_info.get('name', 'unknown')}, tokens={usage.get('tokens', 0)}, cost={pricing['price']}")
    
    return jsonify({
        'success': True,
        'tool': 'wake-up-call',
        'result': result,
        'usage': {
            'tokens': usage.get('tokens', 0),
            'cost': pricing['price']
        }
    })


@api_bp.route('/workplace-translator', methods=['POST'])
@check_api_key
def workplace_translator():
    """
    职场翻译器
    """
    data = request.get_json() or {}
    content = data.get('input', '').strip()
    mode = data.get('options', {}).get('mode', 'decode')
    user_id = data.get('user_id')
    
    # 参数验证
    if not content:
        return jsonify({
            'success': False,
            'error': '请输入要翻译的内容'
        }), 400
    
    if len(content) < 5:
        return jsonify({
            'success': False,
            'error': '输入太短了'
        }), 400
    
    # 构建提示词
    if mode == 'encode':
        user_prompt = f"""用户想表达：{content}

请把这句话翻译成高情商的职场表达方式。"""
    else:
        user_prompt = f"""请翻译以下职场黑话的真实含义：

{content}

按格式输出翻译结果。"""
    
    system_prompt = get_prompt('workplace_translator')
    
    # 调用AI
    result, usage = call_ai_api(user_prompt, system_prompt)
    
    # 获取定价
    pricing = TOOL_PRICING['workplace-translator']
    
    # 记录使用
    if user_id:
        user = get_or_create_user(f"api_user_{user_id}")
        record_usage(user['id'], 'workplace_translator', content[:50], result)
    
    # 更新API Key使用统计
    if hasattr(request, 'api_key_info'):
        increment_api_key_usage(request.api_key_info['id'], usage.get('tokens', 0), pricing['price'])
    
    # 记录日志
    logger.info(f"[API] workplace-translator called by {request.api_key_info.get('name', 'unknown')}, tokens={usage.get('tokens', 0)}, cost={pricing['price']}")
    
    return jsonify({
        'success': True,
        'tool': 'workplace-translator',
        'result': result,
        'usage': {
            'tokens': usage.get('tokens', 0),
            'cost': pricing['price']
        }
    })


@api_bp.route('/argue-simulator', methods=['POST'])
@check_api_key
def argue_simulator():
    """
    吵架模拟器
    """
    data = request.get_json() or {}
    content = data.get('input', '').strip()
    style_map = {'绅士': 'gentleman', '毒舌': 'toxic', '阴阳': 'yin', '碾压': 'overwhelm'}
    style = style_map.get(data.get('options', {}).get('style', '毒舌'), 'toxic')
    user_id = data.get('user_id')
    
    # 参数验证
    if not content:
        return jsonify({
            'success': False,
            'error': '请输入对方说的话'
        }), 400
    
    if len(content) < 5:
        return jsonify({
            'success': False,
            'error': '对方说什么？'
        }), 400
    
    # 构建提示词
    style_names = {
        'gentleman': '绅士反击',
        'toxic': '毒舌反击',
        'yin': '阴阳反击',
        'overwhelm': '碾压反击'
    }
    user_prompt = f"""对方说：{content}

请生成{style_names.get(style, '毒舌反击')}风格的反击话术，3-5句。"""
    
    system_prompt = get_prompt('argument_simulator', style=style)
    
    # 调用AI
    result, usage = call_ai_api(user_prompt, system_prompt)
    
    # 获取定价
    pricing = TOOL_PRICING['argue-simulator']
    
    # 记录使用
    if user_id:
        user = get_or_create_user(f"api_user_{user_id}")
        record_usage(user['id'], 'argument_simulator', content[:50], result)
    
    # 更新API Key使用统计
    if hasattr(request, 'api_key_info'):
        increment_api_key_usage(request.api_key_info['id'], usage.get('tokens', 0), pricing['price'])
    
    # 记录日志
    logger.info(f"[API] argue-simulator called by {request.api_key_info.get('name', 'unknown')}, tokens={usage.get('tokens', 0)}, cost={pricing['price']}")
    
    return jsonify({
        'success': True,
        'tool': 'argue-simulator',
        'result': result,
        'usage': {
            'tokens': usage.get('tokens', 0),
            'cost': pricing['price']
        }
    })


# ============ API Key管理接口 ============

@api_bp.route('/keys', methods=['POST'])
def create_key():
    """
    创建新的API Key
    """
    data = request.get_json() or {}
    name = data.get('name', '')
    
    if not name:
        return jsonify({
            'success': False,
            'error': '请提供API Key名称'
        }), 400
    
    # 生成API Key
    api_key = f"ds_{secrets.token_urlsafe(32)}"
    rate_limit = data.get('rate_limit', RATE_LIMIT)
    
    try:
        key_info = create_api_key(api_key, name, rate_limit)
        
        return jsonify({
            'success': True,
            'message': 'API Key创建成功',
            'api_key': api_key,
            'name': name,
            'rate_limit': rate_limit,
            'rate_unit': f'{rate_limit}次/分钟',
            'created_at': key_info['created_at']
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'创建失败: {str(e)}'
        }), 500


@api_bp.route('/keys', methods=['GET'])
def list_keys():
    """
    列出所有API Key（不显示完整key）
    """
    try:
        keys = get_all_api_keys()
        
        # 隐藏key前缀
        for key in keys:
            if len(key['api_key']) > 10:
                key['api_key'] = key['api_key'][:10] + '...' + key['api_key'][-4:]
        
        return jsonify({
            'success': True,
            'keys': keys
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取失败: {str(e)}'
        }), 500


@api_bp.route('/keys/<key_id>', methods=['DELETE'])
def delete_key(key_id: str):
    """
    删除API Key
    """
    try:
        delete_api_key(key_id)
        
        return jsonify({
            'success': True,
            'message': 'API Key已删除'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'删除失败: {str(e)}'
        }), 500


@api_bp.route('/keys/<key_id>/stats', methods=['GET'])
def key_stats(key_id: str):
    """
    获取API Key使用统计
    """
    try:
        stats = get_api_key_stats(key_id)
        
        if not stats:
            return jsonify({
                'success': False,
                'error': 'API Key不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取失败: {str(e)}'
        }), 500


# ============ 支付宝AI收接口 ============

@api_bp.route('/alipay/create-order', methods=['POST'])
@check_api_key
def alipay_create_order():
    """
    创建支付宝AI收订单
    """
    data = request.get_json() or {}
    tool_name = data.get('tool')
    user_id = data.get('user_id')
    
    if not tool_name or tool_name not in TOOL_PRICING:
        return jsonify({
            'success': False,
            'error': '无效的工具名称'
        }), 400
    
    pricing = TOOL_PRICING[tool_name]
    
    try:
        order = alipay_collect.create_order(
            tool_name=tool_name,
            price=pricing['price'],
            user_id=user_id
        )
        
        return jsonify({
            'success': True,
            'order_id': order['order_id'],
            'payment_token': order['payment_token'],
            'qr_code': order.get('qr_code'),  # 如果生成了二维码
            'amount': pricing['price'],
            'currency': 'CNY'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'创建订单失败: {str(e)}'
        }), 500


@api_bp.route('/alipay/query-order/<order_id>', methods=['GET'])
@check_api_key
def alipay_query_order(order_id: str):
    """
    查询订单状态
    """
    try:
        status = alipay_collect.query_order(order_id)
        
        return jsonify({
            'success': True,
            'order_id': order_id,
            'status': status
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'查询失败: {str(e)}'
        }), 500


@api_bp.route('/alipay/callback', methods=['POST'])
def alipay_callback():
    """
    支付宝回调接口（支付完成后支付宝通知）
    """
    data = request.get_json() or {}
    
    # 验证签名
    if not alipay_collect.verify_callback(data):
        return jsonify({
            'success': False,
            'error': '签名验证失败'
        }), 400
    
    # 处理回调
    try:
        alipay_collect.handle_callback(data)
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"[Alipay] Callback error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
