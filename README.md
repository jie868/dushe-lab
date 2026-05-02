# 毒舌研究所 - Vercel Serverless 适配版本

毒舌研究所 Flask 项目的 Vercel Serverless Functions 适配版本。

## 功能特性

- 🚀 **零成本部署** - 使用 Vercel Hobby Plan 完全免费
- ⚡ **全球加速** - 自动部署到边缘节点
- 🔒 **安全可靠** - 自动 HTTPS，免费 SSL 证书
- 📱 **响应式设计** - 适配手机和桌面端

## 五大工具

| 工具 | 功能 | 价格 |
|-----|------|------|
| 💬 聊天记录鉴定师 | 分析聊天记录，识别套路 | 免费 |
| ⚖️ 前任审判官 | 渣前任正义审判 | 免费 |
| ⚡ 骂醒热线 | 专治嘴硬和执迷不悟 | 免费 |
| 💼 职场话术翻译器 | 破解职场黑话 | 免费 |
| 🔥 吵架模拟器 | 吵架没输过 | 免费 |

## 快速部署

### 一键部署

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone)

### 手动部署

```bash
# 1. 克隆仓库
git clone https://github.com/YOUR_USERNAME/dushu-vercel.git
cd dushu-vercel

# 2. 安装 Vercel CLI (可选)
npm i -g vercel

# 3. 配置环境变量
# 在 Vercel Dashboard 中添加:
# - DEEPSEEK_API_KEY

# 4. 部署
vercel
```

## 目录结构

```
├── api/                    # Serverless Functions
│   ├── utils.py            # 工具函数
│   ├── health.py          # 健康检查
│   ├── analyze.py         # 聊天记录鉴定
│   ├── ex_trial.py        # 前任审判
│   ├── wake_up.py         # 骂醒热线
│   ├── workplace_translate.py  # 职场翻译
│   ├── argument.py        # 吵架模拟
│   └── v1/                # API v1 (AI智能体接口)
│       ├── health.py
│       ├── quote.py
│       └── ...
├── static/                 # 静态资源
│   ├── index.html
│   ├── css/
│   └── js/
├── vercel.json            # Vercel配置
└── requirements.txt       # Python依赖
```

## 环境变量

| 变量名 | 必需 | 说明 |
|-------|-----|------|
| `DEEPSEEK_API_KEY` | ✅ | DeepSeek API Key |
| `OPENAI_API_KEY` | ❌ | OpenAI API Key (备用) |
| `CURRENT_API` | ❌ | 0=DeepSeek, 1=OpenAI |
| `API_KEY` | ❌ | AI智能体认证 |
| `ALIPAY_APP_ID` | ❌ | 支付宝AI收 |

## API 接口

### Web API

| 接口 | 方法 | 说明 |
|-----|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/analyze` | POST | 聊天记录鉴定 |
| `/api/ex-trial` | POST | 前任审判 |
| `/api/wake-up` | POST | 骂醒热线 |
| `/api/workplace-translate` | POST | 职场翻译 |
| `/api/argument` | POST | 吵架模拟 |

### AI智能体 API (v1)

| 接口 | 方法 | 说明 |
|-----|------|------|
| `/api/v1/health` | GET | API健康检查 |
| `/api/v1/quote/<tool>` | GET | 工具询价 |
| `/api/v1/chat-analyzer` | POST | 聊天鉴定 |
| `/api/v1/ex-judge` | POST | 前任审判 |
| `/api/v1/wake-up-call` | POST | 骂醒热线 |
| `/api/v1/workplace-translator` | POST | 职场翻译 |
| `/api/v1/argue-simulator` | POST | 吵架模拟 |

## 部署文档

详细部署说明请查看 [VERCEL部署指南.md](VERCEL部署指南.md)

## 技术栈

- **后端**: Python 3.9+ / Vercel Serverless Functions
- **前端**: HTML5 / CSS3 / Vanilla JavaScript
- **AI**: DeepSeek / OpenAI API
- **部署**: Vercel

## License

MIT License

## 联系方式

如有问题，请提交 Issue。
