# Vercel 部署指南

毒舌研究所 Flask 项目 Vercel Serverless 部署指南

---

## 目录

1. [适配说明](#适配说明)
2. [部署架构](#部署架构)
3. [GitHub仓库创建步骤](#github仓库创建步骤)
4. [Vercel项目创建和关联](#vercel项目创建和关联)
5. [环境变量配置](#环境变量配置)
6. [域名CNAME配置](#域名cname配置)
7. [前端切换](#前端切换)
8. [常见问题排查](#常见问题排查)

---

## 适配说明

### 为什么选择 Vercel？

- **零成本**：Vercel Hobby Plan 完全免费
- **Serverless**：无需管理服务器
- **全球CDN**：自动部署到边缘节点
- **自动HTTPS**：免费SSL证书

### 架构变化

| 原Flask架构 | Vercel适配 |
|------------|-----------|
| SQLite数据库 | localStorage（前端管理）|
| Flask Session | 无状态，Cookie/Token |
| 整站单一进程 | 每个API独立函数 |
| 本地文件系统 | 只读环境 |

### 数据存储策略

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  免费用户    │ ──▶ │ localStorage │     │  每日3次   │
└─────────────┘     └──────────────┘     └─────────────┘
                                          (本地重置)

┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  分享奖励    │ ──▶ │  本地+1次    │     │  即时生效   │
└─────────────┘     └──────────────┘     └─────────────┘

┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  支付宝付费  │ ──▶ │  API验证     │     │  回调记录   │
└─────────────┘     └──────────────┘     └─────────────┘
                   (需接入数据库)
```

---

## 部署架构

```
┌─────────────────────────────────────────────────────────┐
│                      Vercel Edge                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐     ┌──────────────┐     ┌───────────┐ │
│  │   index.html │     │   health.py │     │ analyze.py│ │
│  │   (首页)     │     │   (健康检查) │     │ (聊天鉴定) │ │
│  └──────────────┘     └──────────────┘     └───────────┘ │
│                                                          │
│  ┌──────────────┐     ┌──────────────┐     ┌───────────┐ │
│  │   style.css  │     │  ex_trial.py │     │ wake_up.py│ │
│  │   (样式)     │     │ (前任审判官)  │     │ (骂醒热线) │ │
│  └──────────────┘     └──────────────┘     └───────────┘ │
│                                                          │
│  ┌──────────────┐     ┌──────────────┐     ┌───────────┐ │
│  │    app.js    │     │  workplace_  │     │ argument.py│ │
│  │   (前端逻辑)  │     │   translate  │     │ (吵架模拟) │ │
│  └──────────────┘     └──────────────┘     └───────────┘ │
│                                                          │
│  ┌──────────────────────────────────────────────────────┐│
│  │              API v1 (AI智能体接口)                    ││
│  │   health.py / quote.py / chat_analyzer.py / ...      ││
│  └──────────────────────────────────────────────────────┘│
│                                                          │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
              ┌───────────────────────┐
              │     DeepSeek API      │
              │     (AI能力)          │
              └───────────────────────┘
```

---

## GitHub仓库创建步骤

### 1. 创建新仓库

1. 访问 [GitHub](https://github.com) 并登录
2. 点击右上角 **+** → **New repository**
3. 填写仓库信息：
   - **Repository name**: `dushu-vercel`
   - **Description**: 毒舌研究所 - Vercel部署版本
   - **Private/Public**: 根据需要选择
4. 点击 **Create repository**

### 2. 上传代码

**方式A：命令行**
```bash
cd ./毒舌研究所
git init
git add .
git commit -m "毒舌研究所 Vercel 适配版本"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/dushu-vercel.git
git push -u origin main
```

**方式B：GitHub网页上传**
1. 在仓库页面点击 **uploading an existing file**
2. 拖拽所有文件到上传区域
3. 填写 commit 信息
4. 点击 **Commit changes**

### 3. 目录结构确认

```
dushu-vercel/
├── api/
│   ├── utils.py
│   ├── health.py
│   ├── stats.py
│   ├── user.py
│   ├── analyze.py
│   ├── ex_trial.py
│   ├── wake_up.py
│   ├── workplace_translate.py
│   ├── argument.py
│   ├── share.py
│   └── v1/
│       ├── health.py
│       ├── quote.py
│       ├── chat_analyzer.py
│       ├── ex_judge.py
│       ├── wake_up_call.py
│       ├── workplace_translator.py
│       ├── argue_simulator.py
│       ├── alipay_create_order.py
│       ├── alipay_query_order.py
│       └── alipay_callback.py
├── static/
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── app.js (原版)
│       └── app.vercel.js (Vercel适配版)
├── vercel.json
├── requirements.txt
├── config.py
├── models.py
├── prompts.py
├── api_routes.py
├── alipay_ai_collect.py
└── README.md
```

---

## Vercel项目创建和关联

### 1. 注册/登录Vercel

1. 访问 [Vercel](https://vercel.com)
2. 使用 GitHub 账号登录（推荐）
3. 授权 Vercel 访问你的 GitHub 仓库

### 2. 创建新项目

1. 在 Vercel Dashboard 点击 **Add New** → **Project**
2. 选择 **Import Git Repository**
3. 找到并选择 `dushu-vercel` 仓库
4. 点击 **Import**

### 3. 配置项目

在项目配置页面设置：

| 配置项 | 值 | 说明 |
|-------|-----|------|
| **Framework Preset** | Other | 自定义项目 |
| **Root Directory** | ./ | 默认即可 |
| **Build Command** | (留空) | 使用默认 |
| **Output Directory** | static | 静态文件目录 |
| **Install Command** | pip install -r requirements.txt | 安装依赖 |

### 4. 添加环境变量

点击 **Environment Variables**，添加以下变量：

| 变量名 | 值 | 说明 |
|-------|-----|------|
| `DEEPSEEK_API_KEY` | 你的DeepSeek API Key | AI能力必需 |
| `DEEPSEEK_API_URL` | https://api.deepseek.com/v1/chat/completions | 默认值 |
| `DEEPSEEK_MODEL` | deepseek-chat | 默认值 |
| `OPENAI_API_KEY` | 你的OpenAI API Key | 备用API |
| `CURRENT_API` | 0 | 0=DeepSeek, 1=OpenAI |
| `FREE_USES` | 3 | 每日免费次数 |
| `API_KEY` | 你的API Key | AI智能体认证 |

> **注意**：API Key 等敏感信息不要提交到 GitHub！

### 5. 部署

1. 点击 **Deploy**
2. 等待构建完成（通常 1-2 分钟）
3. 部署成功后获得 URL：`https://your-project.vercel.app`

---

## 环境变量配置

### 必需变量

```bash
# AI API 配置
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
DEEPSEEK_API_URL=https://api.deepseek.com/v1/chat/completions
DEEPSEEK_MODEL=deepseek-chat

# 或者使用 OpenAI
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
CURRENT_API=1  # 切换到 OpenAI
```

### 可选变量

```bash
# 支付宝AI收配置（需要申请）
ALIPAY_APP_ID=your_app_id
ALIPAY_PRIVATE_KEY=your_private_key
ALIPAY_PUBLIC_KEY=alipay_public_key
ALIPAY_SANDBOX=true  # 生产环境设为 false

# API认证
API_KEY=your_custom_api_key
```

### 修改环境变量

1. 进入 Vercel 项目 Dashboard
2. 点击 **Settings** → **Environment Variables**
3. 编辑或添加变量
4. 更改后需要 **Redeploy** 生效

---

## 域名CNAME配置

### 使用自定义域名

1. 购买域名（阿里云、腾讯云等）
2. 在 Vercel 项目设置中点击 **Domains**
3. 输入你的域名，如 `dushu.example.com`
4. 点击 **Add**
5. 在域名服务商添加 CNAME 记录：

| 记录类型 | 主机记录 | 记录值 |
|---------|---------|--------|
| CNAME | dushu | `cname.vercel-dns.com` |

### 验证配置

```bash
# 检查DNS解析
nslookup dushu.example.com

# 预期输出
# Name: dushu.example.com
# Address: 76.76.21.xx
# cname.vercel-dns.com
```

### HTTPS配置

Vercel 自动提供 Let's Encrypt SSL 证书，通常 5 分钟内生效。

---

## 前端切换

### 使用适配版本

将 `static/js/app.vercel.js` 重命名为 `app.js`：

```bash
cd static/js
mv app.js app.flask.js
mv app.vercel.js app.js
```

或者直接修改 `index.html` 中的引用：

```html
<!-- 找到这行 -->
<script src="js/app.js"></script>

<!-- 改为 -->
<script src="js/app.vercel.js"></script>
```

---

## 常见问题排查

### 1. 部署失败

**错误**：Build failed
```
Error: Command "pip install -r requirements.txt" returned non-zero exit status 1
```

**解决**：
- 检查 `requirements.txt` 是否包含正确依赖
- 确认 Python 版本兼容性
- 查看 Vercel 构建日志

### 2. API返回500

**错误**：Internal Server Error

**排查步骤**：
1. 检查环境变量是否配置
2. 确认 `DEEPSEEK_API_KEY` 有效
3. 查看 Vercel 函数日志
4. 检查 API 路由是否正确

### 3. 静态资源404

**问题**：CSS/JS 文件无法加载

**解决**：
- 检查 `vercel.json` 路由配置
- 确认文件路径大小写
- 验证 `outputDirectory` 设置

### 4. AI响应慢

**原因**：Serverless 冷启动

**解决**：
- Vercel Hobby 每月 100 小时执行时间
- 使用量过大可能触发限流
- 考虑升级到 Pro 计划

### 5. CORS 跨域问题

Vercel 已配置 CORS 头，如仍有问题：
- 检查请求头是否正确
- 确认 OPTIONS 请求能正常响应

### 6. 次数不重置

**问题**：每日次数不自动重置

**解决**：
- 检查客户端时间是否正确
- 确认 localStorage 未被禁用
- 手动清除浏览器缓存

### 7. 支付宝回调失败

**问题**：支付后订单状态不更新

**原因**：Serverless 无共享内存，内存订单丢失

**解决**：
- 生产环境建议接入 Turso SQLite 数据库
- 或使用 Vercel KV (Redis)
- 订单数据需要持久化存储

### 8. Vercel 配额限制

| 资源 | Hobby Plan 限制 |
|-----|---------------|
| Serverless Functions | 100小时/月 |
| 带宽 | 100GB/月 |
| 函数执行时间 | 10秒 |
| 请求并发 | 有限制 |

**优化建议**：
- 减少 AI 调用 token 数量
- 合并小请求
- 使用缓存

---

## 后续优化建议

### 1. 接入免费数据库

推荐方案：**Turso**（SQLite边缘数据库）

```python
# 安装客户端
pip install turso-python

# 使用示例
import turso

client = turso.create_client("libsql://your-db.turso.io", "your-auth-token")
```

### 2. 添加Redis缓存

使用 **Upstash**（免费Serverless Redis）：

```python
from upstash_redis import Redis

redis = Redis(url="your-url", token="your-token")
```

### 3. 监控告警

- 使用 Vercel Analytics（免费）
- 配置 Sentry 错误监控
- 设置使用量告警

---

## 总结

部署检查清单：

- [ ] 代码已推送到 GitHub
- [ ] Vercel 项目已创建
- [ ] 环境变量已配置
- [ ] API Key 测试有效
- [ ] 部署成功，URL 可访问
- [ ] 功能测试通过
- [ ] 自定义域名已配置（如需要）

如有问题，请查看 Vercel 函数日志或提交 Issue。

**祝你部署顺利！** 🎉
