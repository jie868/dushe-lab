"""
毒舌研究所 - 数据库模型
使用SQLite存储用户信息和使用记录
"""
import sqlite3
from datetime import datetime
from contextlib import contextmanager
from typing import Optional
from config import DATABASE_PATH

def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@contextmanager
def get_db_cursor():
    """上下文管理器，自动处理数据库连接"""
    conn = get_db()
    try:
        cursor = conn.cursor()
        yield cursor
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def init_db():
    """初始化数据库表"""
    with get_db_cursor() as cursor:
        # 用户表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                openid TEXT UNIQUE,
                unionid TEXT,
                nickname TEXT,
                avatar TEXT,
                free_uses INTEGER DEFAULT 3,
                monthly_expires_at TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 使用记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usage_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                module TEXT NOT NULL,
                input_preview TEXT,
                result_preview TEXT,
                is_paid INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # 分享记录表（用于追踪分享解锁）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS share_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                platform TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # API Keys表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS api_keys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                api_key TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                rate_limit INTEGER DEFAULT 30,
                total_calls INTEGER DEFAULT 0,
                total_tokens INTEGER DEFAULT 0,
                total_revenue REAL DEFAULT 0.0,
                is_active INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                last_used_at TEXT
            )
        ''')
        
        # 创建索引
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_usage_user ON usage_records(user_id)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_usage_module ON usage_records(module)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_api_keys_key ON api_keys(api_key)
        ''')

def get_or_create_user(openid: str, unionid: str = None) -> dict:
    """
    获取或创建用户
    
    Args:
        openid: 微信openid
        unionid: 微信unionid（可选）
    
    Returns:
        用户信息字典
    """
    with get_db_cursor() as cursor:
        # 尝试查找现有用户
        cursor.execute('SELECT * FROM users WHERE openid = ?', (openid,))
        user = cursor.fetchone()
        
        if user:
            return dict(user)
        
        # 创建新用户，送3次免费
        cursor.execute('''
            INSERT INTO users (openid, unionid, free_uses)
            VALUES (?, ?, 3)
        ''', (openid, unionid))
        
        # 返回新创建的用户
        cursor.execute('SELECT * FROM users WHERE openid = ?', (openid,))
        return dict(cursor.fetchone())

def get_user_uses_left(user_id: int) -> int:
    """
    获取用户剩余使用次数
    
    Args:
        user_id: 用户ID
    
    Returns:
        剩余次数（包含月卡折算）
    """
    with get_db_cursor() as cursor:
        cursor.execute('''
            SELECT free_uses, monthly_expires_at FROM users WHERE id = ?
        ''', (user_id,))
        user = cursor.fetchone()
        
        if not user:
            return 0
        
        free_uses = user['free_uses'] or 0
        
        # 检查月卡是否有效
        if user['monthly_expires_at']:
            expires = datetime.fromisoformat(user['monthly_expires_at'])
            if expires > datetime.now():
                return 999  # 月卡有效，无限次
        
        return max(0, free_uses)

def use_credit(user_id: int) -> bool:
    """
    扣除一次使用次数
    
    Args:
        user_id: 用户ID
    
    Returns:
        是否成功扣除
    """
    with get_db_cursor() as cursor:
        # 检查剩余次数
        uses_left = get_user_uses_left(user_id)
        
        if uses_left <= 0:
            return False
        
        # 如果是免费次数，扣除
        cursor.execute('''
            SELECT free_uses, monthly_expires_at FROM users WHERE id = ?
        ''', (user_id,))
        user = cursor.fetchone()
        
        if user['monthly_expires_at']:
            expires = datetime.fromisoformat(user['monthly_expires_at'])
            if expires > datetime.now():
                # 月卡有效，不扣免费次数
                return True
        
        # 扣免费次数
        cursor.execute('''
            UPDATE users SET free_uses = free_uses - 1 WHERE id = ? AND free_uses > 0
        ''', (user_id,))
        
        return cursor.rowcount > 0

def add_free_uses(user_id: int, count: int = 1):
    """
    添加免费次数（分享奖励等）
    """
    with get_db_cursor() as cursor:
        cursor.execute('''
            UPDATE users SET free_uses = free_uses + ? WHERE id = ?
        ''', (count, user_id))

def activate_monthly(user_id: int, months: int = 1):
    """
    激活月卡
    
    Args:
        user_id: 用户ID
        months: 月数
    """
    with get_db_cursor() as cursor:
        cursor.execute('''
            SELECT monthly_expires_at FROM users WHERE id = ?
        ''', (user_id,))
        user = cursor.fetchone()
        
        now = datetime.now()
        
        if user['monthly_expires_at']:
            expires = datetime.fromisoformat(user['monthly_expires_at'])
            if expires > now:
                # 顺延
                new_expires = expires.replace(month=expires.month + months)
            else:
                # 重新开始
                from datetime import timedelta
                new_expires = now + timedelta(days=30 * months)
        else:
            from datetime import timedelta
            new_expires = now + timedelta(days=30 * months)
        
        cursor.execute('''
            UPDATE users SET monthly_expires_at = ? WHERE id = ?
        ''', (new_expires.isoformat(), user_id))

def record_usage(user_id: int, module: str, input_preview: str, result_preview: str, is_paid: bool = False):
    """
    记录使用历史
    """
    with get_db_cursor() as cursor:
        cursor.execute('''
            INSERT INTO usage_records (user_id, module, input_preview, result_preview, is_paid)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, module, input_preview, result_preview[:100], 1 if is_paid else 0))

def record_share(user_id: int, platform: str):
    """
    记录分享
    """
    with get_db_cursor() as cursor:
        cursor.execute('''
            INSERT INTO share_records (user_id, platform) VALUES (?, ?)
        ''', (user_id, platform))
        
        # 分享解锁一次免费
        add_free_uses(user_id, 1)

def get_total_stats() -> dict:
    """
    获取全站统计数据
    """
    with get_db_cursor() as cursor:
        cursor.execute('SELECT COUNT(*) as total_users FROM users')
        total_users = cursor.fetchone()['total_users']
        
        cursor.execute('SELECT COUNT(*) as total_uses FROM usage_records')
        total_uses = cursor.fetchone()['total_uses']
        
        return {
            'total_users': total_users,
            'total_uses': total_uses
        }

def get_user_history(user_id: int, limit: int = 10) -> list:
    """
    获取用户使用历史
    """
    with get_db_cursor() as cursor:
        cursor.execute('''
            SELECT * FROM usage_records 
            WHERE user_id = ? 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (user_id, limit))
        
        return [dict(row) for row in cursor.fetchall()]


# ============ API Key管理函数 ============

def create_api_key(api_key: str, name: str, rate_limit: int = 30) -> dict:
    """
    创建新的API Key
    
    Args:
        api_key: API Key字符串
        name: Key名称/用途
        rate_limit: 速率限制（次/分钟）
    
    Returns:
        创建的API Key信息
    """
    with get_db_cursor() as cursor:
        cursor.execute('''
            INSERT INTO api_keys (api_key, name, rate_limit)
            VALUES (?, ?, ?)
        ''', (api_key, name, rate_limit))
        
        cursor.execute('SELECT * FROM api_keys WHERE api_key = ?', (api_key,))
        return dict(cursor.fetchone())

def verify_api_key(api_key: str) -> Optional[dict]:
    """
    验证API Key是否有效
    
    Args:
        api_key: API Key字符串
    
    Returns:
        Key信息字典，无效返回None
    """
    with get_db_cursor() as cursor:
        cursor.execute('''
            SELECT * FROM api_keys WHERE api_key = ? AND is_active = 1
        ''', (api_key,))
        key = cursor.fetchone()
        
        if key:
            return dict(key)
        return None

def get_all_api_keys() -> list:
    """
    获取所有API Key列表（不包含完整的key）
    
    Returns:
        API Key信息列表
    """
    with get_db_cursor() as cursor:
        cursor.execute('''
            SELECT id, api_key, name, rate_limit, total_calls, total_tokens, 
                   total_revenue, is_active, created_at, last_used_at
            FROM api_keys
            ORDER BY created_at DESC
        ''')
        
        return [dict(row) for row in cursor.fetchall()]

def delete_api_key(key_id_or_key: str) -> bool:
    """
    删除API Key（软删除）
    
    Args:
        key_id_or_key: Key的ID或完整Key字符串
    
    Returns:
        是否删除成功
    """
    with get_db_cursor() as cursor:
        # 尝试按ID删除
        try:
            key_id = int(key_id_or_key)
            cursor.execute('UPDATE api_keys SET is_active = 0 WHERE id = ?', (key_id,))
        except ValueError:
            # 按key字符串删除
            cursor.execute('UPDATE api_keys SET is_active = 0 WHERE api_key = ?', (key_id_or_key,))
        
        return cursor.rowcount > 0

def get_api_key_stats(key_id: str) -> Optional[dict]:
    """
    获取API Key使用统计
    
    Args:
        key_id: Key的ID
    
    Returns:
        统计信息字典
    """
    with get_db_cursor() as cursor:
        try:
            key_id_int = int(key_id)
            cursor.execute('''
                SELECT * FROM api_keys WHERE id = ?
            ''', (key_id_int,))
        except ValueError:
            return None
        
        key = cursor.fetchone()
        if not key:
            return None
        
        return dict(key)

def increment_api_key_usage(key_id: int, tokens: int, revenue: float):
    """
    更新API Key使用统计
    
    Args:
        key_id: Key的ID
        tokens: 本次使用的token数
        revenue: 本次收入（元）
    """
    with get_db_cursor() as cursor:
        cursor.execute('''
            UPDATE api_keys 
            SET total_calls = total_calls + 1,
                total_tokens = total_tokens + ?,
                total_revenue = total_revenue + ?,
                last_used_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (tokens, revenue, key_id))
