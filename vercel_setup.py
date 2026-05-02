#!/usr/bin/env python3
"""
毒舌研究所 - Vercel部署辅助脚本
运行此脚本初始化项目配置
"""

import os
import json

def main():
    print("=" * 50)
    print("毒舌研究所 - Vercel部署辅助工具")
    print("=" * 50)
    print()
    
    # 1. 检查目录结构
    print("[1/4] 检查目录结构...")
    required_dirs = ['api', 'api/v1', 'static', 'static/css', 'static/js']
    required_files = [
        'vercel.json',
        'requirements.txt',
        'api/utils.py',
        'api/health.py',
        'api/analyze.py',
        'static/index.html'
    ]
    
    missing = []
    for d in required_dirs:
        if not os.path.exists(d):
            os.makedirs(d, exist_ok=True)
            print(f"  创建目录: {d}")
    
    for f in required_files:
        if not os.path.exists(f):
            missing.append(f)
            print(f"  缺失文件: {f}")
    
    if missing:
        print(f"\n缺少 {len(missing)} 个必需文件，请检查！")
    else:
        print("  目录结构检查完成 ✓")
    
    # 2. 检查环境变量
    print("\n[2/4] 检查环境变量...")
    env_vars = [
        'DEEPSEEK_API_KEY',
        'OPENAI_API_KEY', 
        'ALIPAY_APP_ID',
        'API_KEY'
    ]
    
    for var in env_vars:
        value = os.environ.get(var, '')
        if value:
            print(f"  {var}: 已设置 ✓")
        else:
            print(f"  {var}: 未设置 (可选)")
    
    # 3. 生成vercel.json
    print("\n[3/4] 生成 vercel.json...")
    vercel_config = {
        "version": 2,
        "buildCommand": None,
        "installCommand": "pip install -r requirements.txt",
        "framework": None,
        "outputDirectory": "static",
        "routes": [
            {"src": "/api/health", "dest": "/api/health.py"},
            {"src": "/api/stats", "dest": "/api/stats.py"},
            {"src": "/api/user", "dest": "/api/user.py"},
            {"src": "/api/analyze", "dest": "/api/analyze.py"},
            {"src": "/api/ex-trial", "dest": "/api/ex_trial.py"},
            {"src": "/api/wake-up", "dest": "/api/wake_up.py"},
            {"src": "/api/workplace-translate", "dest": "/api/workplace_translate.py"},
            {"src": "/api/argument", "dest": "/api/argument.py"},
            {"src": "/api/share", "dest": "/api/share.py"},
            {"src": "/api/v1/(.*)", "dest": "/api/v1/$1.py"},
            {"src": "/css/(.*)", "dest": "/static/css/$1"},
            {"src": "/js/(.*)", "dest": "/static/js/$1"},
            {"src": "/(.*)", "dest": "/static/$1"}
        ],
        "env": {"FLASK_ENV": "production"},
        "headers": [
            {"source": "/(.*)", "headers": [
                {"key": "X-Content-Type-Options", "value": "nosniff"},
                {"key": "X-Frame-Options", "value": "DENY"}
            ]},
            {"source": "/api/(.*)", "headers": [
                {"key": "Access-Control-Allow-Origin", "value": "*"},
                {"key": "Access-Control-Allow-Methods", "value": "GET, POST, OPTIONS"},
                {"key": "Access-Control-Allow-Headers", "value": "Content-Type, X-Openid, X-API-Key"}
            ]}
        ]
    }
    
    with open('vercel.json', 'w', encoding='utf-8') as f:
        json.dump(vercel_config, f, indent=2, ensure_ascii=False)
    print("  vercel.json 已生成 ✓")
    
    # 4. 部署说明
    print("\n[4/4] 部署步骤说明:")
    print("""
    1. 将项目推送到 GitHub:
       git init
       git add .
       git commit -m "毒舌研究所 Vercel版本"
       git remote add origin https://github.com/YOUR_USERNAME/dushu-vercel.git
       git push -u origin main

    2. 在 Vercel 创建项目:
       - 访问 https://vercel.com
       - 使用 GitHub 登录
       - Import 你的仓库
       - 配置环境变量

    3. 必须配置的环境变量:
       - DEEPSEEK_API_KEY (必需)
       
    4. 可选配置:
       - API_KEY (AI智能体认证)
       - ALIPAY_APP_ID (支付宝AI收)

    5. 部署完成后访问:
       https://your-project.vercel.app
    """)
    
    print("=" * 50)
    print("初始化完成！")
    print("=" * 50)

if __name__ == "__main__":
    main()
