"""
毒舌研究所 - Flask主程序
提供API接口和页面服务
"""
import json
import re
import hashlib
import time
import requests
from flask import Flask, request, jsonify, render_template, send_from_directory
from config import (
    SECRET_KEY, DEBUG, HOST, PORT,
    DEEPSEEK_API_KEY, DEEPSEEK_API_URL, DEEPSEEK_MODEL,
    OPENAI_API_KEY, OPENAI_API_URL, OPENAI_MODEL,
    CURRENT_API, FREE_USES
)
from models import (
    init_db, get_or_create_user, get_user_uses_left, 
    use_credit, add_free_uses, record_usage, record_share,
    get_total_stats, get_user_history
)
from prompts import get_prompt
from api_routes import api_bp  # 导入API路由蓝图

app = Flask(__name__, static_folder='static')
app.secret_key = SECRET_KEY

# 注册API蓝图
app.register_blueprint(api_bp)

# 初始化数据库
init_db()

# ============ 工具函数 ============

def call_ai_api(prompt: str, system_prompt: str = "") -> str:
    """
    调用AI API生成内容
    
    Args:
        prompt: 用户输入的提示
        system_prompt: 系统提示（可选）
    
    Returns:
        AI生成的内容
    """
    # 选择API配置
    if CURRENT_API == 0:
        api_key = DEEPSEEK_API_KEY
        api_url = DEEPSEEK_API_URL
        model = DEEPSEEK_MODEL
    else:
        api_key = OPENAI_API_KEY
        api_url = OPENAI_API_URL
        model = OPENAI_MODEL
    
    if not api_key:
        return "⚠️ AI服务暂不可用，请联系管理员配置API Key"
    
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
        return result['choices'][0]['message']['content']
    
    except requests.exceptions.Timeout:
        return "⏰ AI响应超时，请稍后重试"
    except requests.exceptions.RequestException as e:
        return f"❌ AI服务出错: {str(e)}"
    except KeyError:
        return "⚠️ AI返回格式异常，请稍后重试"

def get_openid_from_code(code: str) -> str:
    """
    通过微信授权code获取openid
    实际部署时需要替换为真实的微信接口调用
    """
    # 这里是占位，实际需要调用微信接口
    # https://api.weixin.qq.com/sns/jscode2session?appid=APPID&secret=SECRET&js_code=CODE&grant_type=authorization_code
    return hashlib.md5(f"user_{code}_{time.time()}".encode()).hexdigest()[:16]

def verify_user() -> tuple:
    """
    验证用户身份
    
    Returns:
        (user_id, error_message)
    """
    # 优先从header获取（微信小程序场景）
    openid = request.headers.get('X-Openid')
    
    if not openid:
        # 尝试从cookie获取
        openid = request.cookies.get('openid')
    
    if not openid:
        # 尝试从参数获取
        openid = request.args.get('openid')
    
    if not openid:
        # 生成临时ID用于开发测试
        if DEBUG:
            openid = f"dev_user_{int(time.time())}"
        else:
            return None, "请先登录"
    
    user = get_or_create_user(openid)
    return user['id'], None

# ============ Web API路由（原有）============

@app.route('/api/health')
def health_check():
    """健康检查接口"""
    return jsonify({"status": "ok", "message": "毒舌研究所运行中"})

@app.route('/api/stats')
def get_stats():
    """获取全站统计数据"""
    stats = get_total_stats()
    return jsonify({
        "total_users": stats['total_users'],
        "total_uses": stats['total_uses']
    })

@app.route('/api/user', methods=['GET', 'POST'])
def handle_user():
    """用户接口 - 登录/获取信息"""
    if request.method == 'POST':
        data = request.get_json() or {}
        code = data.get('code')  # 微信授权code
        
        if code:
            openid = get_openid_from_code(code)
        else:
            openid = data.get('openid')
        
        if not openid:
            return jsonify({"error": "缺少用户标识"}), 400
        
        user = get_or_create_user(openid)
        uses_left = get_user_uses_left(user['id'])
        
        return jsonify({
            "id": user['id'],
            "openid": user['openid'],
            "free_uses": uses_left,
            "monthly_active": user['monthly_expires_at'] is not None
        })
    
    # GET 请求
    user_id, error = verify_user()
    if error:
        return jsonify({"free_uses": FREE_USES})  # 返回默认次数
    
    uses_left = get_user_uses_left(user_id)
    return jsonify({"free_uses": uses_left})

@app.route('/api/analyze', methods=['POST'])
def analyze_chat():
    """聊天记录鉴定师"""
    user_id, error = verify_user()
    if error:
        return jsonify({"error": error}), 401
    
    data = request.get_json() or {}
    chat_content = data.get('content', '').strip()
    relationship = data.get('relationship', '朋友')
    
    if not chat_content:
        return jsonify({"error": "请输入聊天记录"}), 400
    
    if len(chat_content) < 10:
        return jsonify({"error": "聊天记录太短了，至少输入10个字"}), 400
    
    # 检查使用次数
    if not use_credit(user_id):
        return jsonify({"error": "使用次数已用完，请充值"}), 402
    
    # 构建提示词
    user_prompt = f"""请分析以下聊天记录（关系：{relationship}）：

{chat_content}

请按照你设定的格式进行鉴定分析。"""

    system_prompt = get_prompt('chat_analyzer', relationship=relationship)
    
    # 调用AI
    result = call_ai_api(user_prompt, system_prompt)
    
    # 记录使用
    record_usage(user_id, 'chat_analyzer', chat_content[:50], result)
    
    return jsonify({
        "result": result,
        "uses_left": get_user_uses_left(user_id)
    })

@app.route('/api/ex-trial', methods=['POST'])
def ex_trial():
    """前任审判官"""
    user_id, error = verify_user()
    if error:
        return jsonify({"error": error}), 401
    
    data = request.get_json() or {}
    ex_behavior = data.get('content', '').strip()
    style = data.get('style', 'normal')
    
    if not ex_behavior:
        return jsonify({"error": "请描述前任的言行"}), 400
    
    if len(ex_behavior) < 10:
        return jsonify({"error": "描述太短了，多说点让我审判"}), 400
    
    if not use_credit(user_id):
        return jsonify({"error": "使用次数已用完，请充值"}), 402
    
    # 构建提示词
    user_prompt = f"""【待审判案件】
前任的言行如下：

{ex_behavior}

请以情感法庭审判官的身份，对以上言行进行审判，生成正式判决书。"""

    system_prompt = get_prompt('ex_analyzer', style=style)
    
    result = call_ai_api(user_prompt, system_prompt)
    record_usage(user_id, 'ex_analyzer', ex_behavior[:50], result)
    
    return jsonify({
        "result": result,
        "uses_left": get_user_uses_left(user_id)
    })

@app.route('/api/wake-up', methods=['POST'])
def wake_up():
    """骂醒热线"""
    user_id, error = verify_user()
    if error:
        return jsonify({"error": error}), 401
    
    data = request.get_json() or {}
    situation = data.get('content', '').strip()
    level = data.get('level', 'normal')
    
    if not situation:
        return jsonify({"error": "请描述你的情况"}), 400
    
    if len(situation) < 10:
        return jsonify({"error": "说清楚点，让我知道你纠结什么"}), 400
    
    if not use_credit(user_id):
        return jsonify({"error": "使用次数已用完，请充值"}), 402
    
    # 构建提示词
    level_desc = {'gentle': '温柔骂', 'normal': '毒舌骂', 'extreme': '极限骂'}
    user_prompt = f"""用户的情况：
{situation}

请以{level_desc.get(level, '毒舌骂')}的方式，把这个执迷不悟的人骂醒！"""

    system_prompt = get_prompt('wake_up', level=level)
    
    result = call_ai_api(user_prompt, system_prompt)
    record_usage(user_id, 'wake_up', situation[:50], result)
    
    return jsonify({
        "result": result,
        "uses_left": get_user_uses_left(user_id)
    })

@app.route('/api/workplace-translate', methods=['POST'])
def workplace_translate():
    """职场话术翻译器"""
    user_id, error = verify_user()
    if error:
        return jsonify({"error": error}), 401
    
    data = request.get_json() or {}
    content = data.get('content', '').strip()
    mode = data.get('mode', 'forward')  # forward=正向翻译, backward=反向翻译
    
    if not content:
        return jsonify({"error": "请输入要翻译的内容"}), 400
    
    if len(content) < 5:
        return jsonify({"error": "输入太短了"}), 400
    
    if not use_credit(user_id):
        return jsonify({"error": "使用次数已用完，请充值"}), 402
    
    # 构建提示词
    if mode == 'backward':
        user_prompt = f"""用户想表达：{content}

请把这句话翻译成高情商的职场表达方式。"""
        system_prompt = get_prompt('workplace_translator')
    else:
        user_prompt = f"""请翻译以下职场黑话的真实含义：

{content}

按格式输出翻译结果。"""
        system_prompt = get_prompt('workplace_translator')
    
    result = call_ai_api(user_prompt, system_prompt)
    record_usage(user_id, 'workplace_translator', content[:50], result)
    
    return jsonify({
        "result": result,
        "uses_left": get_user_uses_left(user_id)
    })

@app.route('/api/argument', methods=['POST'])
def argument_simulator():
    """吵架模拟器"""
    user_id, error = verify_user()
    if error:
        return jsonify({"error": error}), 401
    
    data = request.get_json() or {}
    content = data.get('content', '').strip()
    style = data.get('style', 'toxic')
    
    if not content:
        return jsonify({"error": "请输入对方说的话"}), 400
    
    if len(content) < 5:
        return jsonify({"error": "对方说什么？"}), 400
    
    if not use_credit(user_id):
        return jsonify({"error": "使用次数已用完，请充值"}), 402
    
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
    
    result = call_ai_api(user_prompt, system_prompt)
    record_usage(user_id, 'argument_simulator', content[:50], result)
    
    return jsonify({
        "result": result,
        "uses_left": get_user_uses_left(user_id)
    })

@app.route('/api/share', methods=['POST'])
def share_reward():
    """分享奖励"""
    user_id, error = verify_user()
    if error:
        return jsonify({"error": error}), 401
    
    data = request.get_json() or {}
    platform = data.get('platform', 'unknown')
    
    record_share(user_id, platform)
    add_free_uses(user_id, 1)
    
    return jsonify({
        "message": "分享成功，解锁1次免费使用",
        "uses_left": get_user_uses_left(user_id)
    })

# ============ 页面路由 ============

@app.route('/')
def index():
    """首页"""
    return send_from_directory('static', 'index.html')

@app.route('/css/<path:filename>')
def serve_css(filename):
    """提供CSS文件"""
    return send_from_directory('static/css', filename)

@app.route('/js/<path:filename>')
def serve_js(filename):
    """提供JS文件"""
    return send_from_directory('static/js', filename)

# ============ 启动 ============

if __name__ == '__main__':
    app.run(host=HOST, port=PORT, debug=DEBUG)
