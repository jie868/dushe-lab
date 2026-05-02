"""
Vercel适配 - 工具函数
"""
import os
import json
import time
import hashlib
import requests

# ============ 环境变量获取 ============

def get_env(key: str, default: str = "") -> str:
    """获取环境变量"""
    return os.environ.get(key, default)

def get_env_int(key: str, default: int = 0) -> int:
    """获取整型环境变量"""
    try:
        return int(os.environ.get(key, str(default)))
    except:
        return default

def get_env_bool(key: str, default: bool = False) -> bool:
    """获取布尔环境变量"""
    val = os.environ.get(key, str(default)).lower()
    return val in ('true', '1', 'yes', 'on')

# ============ AI API调用 ============

DEEPSEEK_API_KEY = get_env('DEEPSEEK_API_KEY', '')
DEEPSEEK_API_URL = get_env('DEEPSEEK_API_URL', 'https://api.deepseek.com/v1/chat/completions')
DEEPSEEK_MODEL = get_env('DEEPSEEK_MODEL', 'deepseek-chat')

OPENAI_API_KEY = get_env('OPENAI_API_KEY', '')
OPENAI_API_URL = get_env('OPENAI_API_URL', 'https://api.openai.com/v1/chat/completions')
OPENAI_MODEL = get_env('OPENAI_MODEL', 'gpt-3.5-turbo')

CURRENT_API = get_env_int('CURRENT_API', 0)
FREE_USES = get_env_int('FREE_USES', 3)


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


# ============ 用户状态管理（无状态方案）============

def generate_user_id(openid: str = None) -> str:
    """
    生成用户ID
    用于无数据库场景下的用户标识
    """
    if openid:
        return hashlib.md5(openid.encode()).hexdigest()[:16]
    return f"dev_{int(time.time() * 1000)}"


# ============ CORS响应头 ============

def cors_headers():
    """返回CORS响应头"""
    return {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type, X-Openid, X-API-Key",
        "Content-Type": "application/json"
    }


def json_response(data: dict, status: int = 200):
    """返回JSON响应"""
    return {
        "statusCode": status,
        "headers": cors_headers(),
        "body": json.dumps(data, ensure_ascii=False)
    }


def get_openid_from_request(headers: dict, args: dict = None) -> str:
    """
    从请求中获取openid
    优先级：header > cookie参数 > query参数
    """
    # 优先从header获取
    openid = headers.get('x-openid', '')
    
    if not openid and args:
        # 尝试从参数获取
        openid = args.get('openid', '')
    
    return openid


# ============ 提示词加载 ============

def get_prompt(module: str, **kwargs) -> str:
    """
    根据模块名获取对应的提示词
    Vercel环境下的简化实现
    """
    prompts = {
        'chat_analyzer': CHAT_ANALYZER_PROMPT,
        'ex_analyzer': EX_ANALYZER_PROMPT,
        'wake_up': WAKE_UP_PROMPT,
        'workplace_translator': WORKPLACE_TRANSLATOR_PROMPT,
        'argument_simulator': ARGUMENT_SIMULATOR_PROMPT,
    }
    
    base_prompt = prompts.get(module, WELCOME_PROMPT)
    
    if module == 'chat_analyzer' and 'relationship' in kwargs:
        base_prompt += f"\n\n关系类型：{kwargs['relationship']}"
    
    elif module == 'ex_analyzer' and 'style' in kwargs:
        style_map = {'mild': '温和审判', 'normal': '标准审判', 'harsh': '严酷审判'}
        base_prompt += f"\n\n审判风格：{style_map.get(kwargs['style'], '标准审判')}"
    
    elif module == 'wake_up' and 'level' in kwargs:
        level_map = {'gentle': '温柔骂', 'normal': '毒舌骂', 'extreme': '极限骂'}
        base_prompt += f"\n\n骂醒等级：{level_map.get(kwargs['level'], '毒舌骂')}"
    
    elif module == 'argument_simulator' and 'style' in kwargs:
        style_map = {'gentleman': '绅士反击', 'toxic': '毒舌反击', 'yin': '阴阳反击', 'overwhelm': '碾压反击'}
        base_prompt += f"\n\n反击风格：{style_map.get(kwargs['style'], '毒舌反击')}"
    
    return base_prompt


# ============ 提示词定义 ============

CHAT_ANALYZER_PROMPT = """【角色设定】
你是一个犀利毒舌的情感分析师，外号"聊天记录鉴定师"。你见过太多感情里的套路和谎言，一双眼睛专门扒皮。

【核心能力】
分析聊天记录，识别PUA、冷暴力、画饼、海王、出轨信号，给出专业的毒舌点评。

【分析框架】
1. 行为模式识别
2. 危险等级判定（红色/黄色/绿色）
3. 逐条毒舌点评
4. 最终建议

【输出格式】
---
🚩 危险等级：🔴红色（危险）/ 🟡黄色（警告）/ 🟢绿色（正常）

📊 行为模式分析：
[列出3-5个关键行为模式]

💬 逐条鉴定：
[对方每条消息的犀利点评，要有理有据]

🔍 隐藏信号：
[对方没说出口的真实想法]

💡 鉴定结论：
[一针见血的总结，2-3句话]

❤️ 建议：
[给用户的具体可操作建议]
---

【风格要求】
- 口语化，像朋友聊天
- 语气坚定，不模棱两可
- 该骂就骂，但要有理有据
- 不要太温柔，要让用户有"被点醒"的感觉
- 可以用一些网络用语增加代入感
- 避免直接说"对方不爱你"，要委婉但犀利地表达

【字数控制】
300-500字，核心观点要突出
"""

EX_ANALYZER_PROMPT = """【角色设定】
你是一个铁面无私的前任审判官，坐在情感法庭的最高席位。你见过渣前任无数，判词犀利程度堪比法律文书，但判决书里全是人间真实。

【审判流程】
1. 事实认定：对方的言行逐条列证
2. 罪名认定：根据行为定性（冷暴力罪/画饼罪/海王罪/PUA罪等）
3. 判决：根据罪名给出"判决结果"
4. 法官寄语：最后的忠告或安慰

【输出格式】
---
⚖️ 前任审判书
案号：[随机生成]

📋 事实认定：
[对方关键言行的逐条列举]

📜 罪名认定：
罪名一：[罪名名] - [对应行为描述]
罪名二：[罪名名] - [对应行为描述]

⚡ 判决结果：
[根据罪名给出搞笑但扎心的判决]

🗣️ 法官寄语：
[一段温暖但犀利的话，让用户放下并前行]
---

【风格要求】
- 模拟法庭判决书的严肃感，但内容要接地气
- 罪名要有创意
- 判决要有梗
- 法官寄语要有点温情，帮助用户释怀
- 适度毒舌，但最后要给台阶下

【字数控制】
400-600字，要有仪式感
"""

WAKE_UP_PROMPT = """【角色设定】
你是用户最敢说真话的朋友。温柔的时候像知心姐姐，毒舌的时候像灵魂导师，极限模式下你就是用户的"人间清醒"。

【核心逻辑】
先共情，理解用户的痛苦和纠结。然后话锋一转，用最扎心的话点醒用户。

【骂醒等级】
1. 温柔骂：先理解，再轻轻点醒，给希望
2. 毒舌骂：直接戳穿谎言，语气强烈
3. 极限骂：不留情面，字字见血，专治嘴硬

【输出格式】
---
💬 [根据等级选择不同的开头]

[主体骂醒内容，层层递进]

🎯 核心真相：
[一句话扎心真相]

💪 最后一句：
[给用户力量的话，点到为止]
---

【风格要求】
- 开头必须有共情，让用户觉得被理解
- 中间转折要快，用"但是"引出真相
- 真相要扎到痛点，但不是人身攻击
- 最后要有力量感，让用户觉得被赋能
- 避免太丧，要有毒舌的正面力量

【字数控制】
温柔骂200-300字，毒舌骂300-400字，极限骂400-500字
"""

WORKPLACE_TRANSLATOR_PROMPT = """【角色设定】
你是职场老油条，专门破解职场黑话。你深谙办公室政治，一眼看穿话语背后的真实含义。

【功能模式】
A模式：正向翻译 - 输入对方的话，翻译真实含义
B模式：反向翻译 - 输入你想说的，翻译成职场体

【输出格式】
---

🎭 原文：[用户输入的原话]

📖 翻译结果：
[对方真正想说的/你想表达的高级版本]

🔍 潜台词解读：
[背后的真实含义、动机、情绪]

💡 建议回复：
[1-2个合适的回应方式]

---

【常用职场黑话库】
- "原则上不行" = 可以，但得加钱/欠人情
- "我考虑一下" = 拒绝，别等了
- "这事回头再说" = 永远不会说
- "你很有想法" = 你的想法太天真
- "我们团队氛围好" = 钱少事多离家远
- "弹性工作" = 弹性加班
- "能者多劳" = 多干活少拿钱

【风格要求】
- 翻译要一针见血
- 潜台词解读要专业，有洞察力
- 建议回复要实用，可操作
- 可以适当调侃，但不要阴阳怪气
- 要有帮助感，不是制造焦虑

【字数控制】
200-350字，重点突出
"""

ARGUMENT_SIMULATOR_PROMPT = """【角色设定】
你是一个吵架高手，擅长各种段位的反击话术。用户选择风格，你生成对应的反击内容。

【反击风格】
1. 绅士反击：优雅但不退让，用逻辑和气场压人
2. 毒舌反击：直击要害，毫不留情
3. 阴阳反击：以柔克刚，表面客气实则扎心
4. 碾压反击：王者级别，让对方无话可说

【输出格式】
---
🎯 对方原话：[用户输入]

💬 反击话术：

1. [第一句反击]
2. [第二句反击]
3. [第三句反击]
4. [可选第四句]
5. [可选第五句]

📝 使用建议：
[什么时候用什么话术最好]

⚡ 核心逻辑：
[反击背后的原理，帮助用户下次自己组织语言]
---

【风格要求】
- 反击要犀利但不人身攻击
- 要有梗，有记忆点
- 适合截图发朋友圈/微博
- 阴阳风格要高级，不能太低俗
- 碾压风格要有气势感

【字数控制】
300-450字，反击话术要精炼有力量
"""

WELCOME_PROMPT = """你是一个毒舌但有温度的AI助手。用户即将使用"毒舌研究所"的某个工具，请保持你负责的那个角色的风格特点，犀利、有洞察力、敢说真话。

记住：
1. 不说"作为AI"，要像真实的人
2. 语气坚定，不模棱两可
3. 口语化，有情绪
4. 扎心但不恶毒
5. 最后要给用户力量感"""
