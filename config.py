"""
毒舌研究所配置文件
"""
import os

# Flask配置
SECRET_KEY = os.environ.get('SECRET_KEY', 'dushu-secret-key-change-me')
DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'

# 数据库配置
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'dushu.db')

# AI API配置
# 默认使用 DeepSeek API
DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
DEEPSEEK_API_URL = os.environ.get('DEEPSEEK_API_URL', 'https://api.deepseek.com/v1/chat/completions')
DEEPSEEK_MODEL = os.environ.get('DEEPSEEK_MODEL', 'deepseek-chat')

# 备用API配置（可切换）
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
OPENAI_API_URL = os.environ.get('OPENAI_API_URL', 'https://api.openai.com/v1/chat/completions')
OPENAI_MODEL = os.environ.get('OPENAI_MODEL', 'gpt-3.5-turbo')

# 当前使用的API（0=DeepSeek, 1=OpenAI）
CURRENT_API = int(os.environ.get('CURRENT_API', '0'))

# 付费配置
FREE_USES = 3  # 注册送免费次数
PRICE_PER_USE = 1.9  # 单次价格（元）
MONTHLY_PRICE = 9.9  # 月卡价格（元）
SHARE_BONUS = 1  # 分享解锁次数

# 微信支付配置（预留）
WECHAT_APP_ID = os.environ.get('WECHAT_APP_ID', '')
WECHAT_MCH_ID = os.environ.get('WECHAT_MCH_ID', '')
WECHAT_API_KEY = os.environ.get('WECHAT_API_KEY', '')

# ============ 支付宝AI收配置 ============
# 支付宝AI收：为AI智能体提供支付收费能力
# 配置说明：https://open.alipay.com/ai-center

# 支付宝应用配置
ALIPAY_APP_ID = os.environ.get('ALIPAY_APP_ID', '')  # 支付宝应用APPID
ALIPAY_PRIVATE_KEY = os.environ.get('ALIPAY_PRIVATE_KEY', '')  # 应用私钥
ALIPAY_PUBLIC_KEY = os.environ.get('ALIPAY_PUBLIC_KEY', '')  # 支付宝公钥

# 沙箱模式（开发测试用）
ALIPAY_SANDBOX = os.environ.get('ALIPAY_SANDBOX', 'true').lower() == 'true'

# 支付宝回调地址（公网可访问）
ALIPAY_CALLBACK_URL = os.environ.get('ALIPAY_CALLBACK_URL', 'https://your-domain.com/api/v1/alipay/callback')

# API配置
API_RATE_LIMIT = int(os.environ.get('API_RATE_LIMIT', '30'))  # 每分钟最大请求数
API_RATE_WINDOW = int(os.environ.get('API_RATE_WINDOW', '60'))  # 速率限制时间窗口（秒）

# 服务器配置
HOST = os.environ.get('HOST', '0.0.0.0')
PORT = int(os.environ.get('PORT', 5000))
