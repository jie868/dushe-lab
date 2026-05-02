# 毒舌研究所 API 文档

## 概述

毒舌研究所 API 为 AI 智能体提供标准 REST 接口，支持 5 个工具的调用和支付宝 AI 收支付集成。

**基础 URL**: `https://your-domain.com/api/v1`

---

## 认证方式

### API Key 认证

所有 API 请求必须在请求头中包含 `X-API-Key`:

```bash
curl -H "X-API-Key: ds_xxxxx" https://your-domain.com/api/v1/chat-analyzer
```

### 获取 API Key

联系管理员创建 API Key，或使用管理接口：

```bash
# 创建新 API Key
curl -X POST https://your-domain.com/api/v1/keys \
  -H "Content-Type: application/json" \
  -d '{"name": "我的智能体"}'
```

---

## 通用说明

### 请求格式

```json
POST /api/v1/{tool_name}
Content-Type: application/json

{
  "input": "用户输入的文本",
  "options": {
    // 工具特定选项（可选）
  },
  "user_id": "optional"
}
```

### 响应格式

```json
{
  "success": true,
  "tool": "chat-analyzer",
  "result": "AI生成的毒舌分析内容",
  "usage": {
    "tokens": 1234,
    "cost": 0.05
  }
}
```

### 错误响应

```json
{
  "success": false,
  "error": "错误信息描述"
}
```

---

## 工具列表与定价

| 工具名称 | 端点 | 价格 | 说明 |
|---------|------|------|------|
| 聊天记录鉴定师 | `chat-analyzer` | 0.05元/次 | 分析聊天记录识别信号 |
| 前任审判官 | `ex-judge` | 0.05元/次 | 对前任言行进行审判 |
| 骂醒热线 | `wake-up-call` | 0.03元/次 | 把执迷不悟的人骂醒 |
| 职场翻译器 | `workplace-translator` | 0.03元/次 | 翻译职场黑话 |
| 吵架模拟器 | `argue-simulator` | 0.05元/次 | 生成反击话术 |

---

## API 端点详解

### 1. 聊天记录鉴定师

**端点**: `POST /api/v1/chat-analyzer`

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| input | string | 是 | 聊天记录内容（≥10字）|
| options.relationship_type | string | 否 | 关系类型：暧昧/恋爱/已婚/朋友（默认朋友）|
| user_id | string | 否 | 用户标识 |

**请求示例**:
```bash
curl -X POST https://your-domain.com/api/v1/chat-analyzer \
  -H "X-API-Key: ds_xxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "input": "男: 在干嘛？\n女: 在上班\n男: 哦",
    "options": {"relationship_type": "暧昧"}
  }'
```

**响应示例**:
```json
{
  "success": true,
  "tool": "chat-analyzer",
  "result": "🚩 危险等级：🟡黄色（警告）\n\n📊 行为模式分析：...",
  "usage": {
    "tokens": 856,
    "cost": 0.05
  }
}
```

---

### 2. 前任审判官

**端点**: `POST /api/v1/ex-judge`

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| input | string | 是 | 前任的言行描述（≥10字）|
| options.trial_style | string | 否 | 审判风格：温和/标准/严酷（默认标准）|
| user_id | string | 否 | 用户标识 |

**请求示例**:
```bash
curl -X POST https://your-domain.com/api/v1/ex-judge \
  -H "X-API-Key: ds_xxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "input": "分手两个月，从来没主动联系过我，但朋友圈发得比谁都勤",
    "options": {"trial_style": "严酷"}
  }'
```

**响应示例**:
```json
{
  "success": true,
  "tool": "ex-judge",
  "result": "⚖️ 前任审判书\n案号：2024-DS-001...\n\n📋 事实认定：...",
  "usage": {
    "tokens": 1023,
    "cost": 0.05
  }
}
```

---

### 3. 骂醒热线

**端点**: `POST /api/v1/wake-up-call`

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| input | string | 是 | 用户的情况描述（≥10字）|
| options.intensity | string | 否 | 骂醒强度：温柔/毒舌/极限（默认毒舌）|
| user_id | string | 否 | 用户标识 |

**请求示例**:
```bash
curl -X POST https://your-domain.com/api/v1/wake-up-call \
  -H "X-API-Key: ds_xxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "input": "他说会分手后联系我，但已经一周没消息了，我该等他吗？",
    "options": {"intensity": "极限"}
  }'
```

**响应示例**:
```json
{
  "success": true,
  "tool": "wake-up-call",
  "result": "💬 我知道你很难受...\n\n🎯 核心真相：你这不是爱情，是上瘾！...",
  "usage": {
    "tokens": 756,
    "cost": 0.03
  }
}
```

---

### 4. 职场翻译器

**端点**: `POST /api/v1/workplace-translator`

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| input | string | 是 | 要翻译的职场话（≥5字）|
| options.mode | string | 否 | 模式：decode（破译黑话）/ encode（翻译成高情商话）（默认decode）|
| user_id | string | 否 | 用户标识 |

**请求示例**:
```bash
# 破译职场黑话
curl -X POST https://your-domain.com/api/v1/workplace-translator \
  -H "X-API-Key: ds_xxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "input": "领导说：小王，你很有想法",
    "options": {"mode": "decode"}
  }'

# 翻译成高情商表达
curl -X POST https://your-domain.com/api/v1/workplace-translator \
  -H "X-API-Key: ds_xxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "input": "我想辞职",
    "options": {"mode": "encode"}
  }'
```

**响应示例**:
```json
{
  "success": true,
  "tool": "workplace-translator",
  "result": "🎭 原文：领导说：小王，你很有想法\n\n📖 翻译结果：你的想法太天真了\n\n🔍 潜台词解读：...",
  "usage": {
    "tokens": 623,
    "cost": 0.03
  }
}
```

---

### 5. 吵架模拟器

**端点**: `POST /api/v1/argue-simulator`

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| input | string | 是 | 对方说的话（≥5字）|
| options.style | string | 否 | 反击风格：绅士/毒舌/阴阳/碾压（默认毒舌）|
| user_id | string | 否 | 用户标识 |

**请求示例**:
```bash
curl -X POST https://your-domain.com/api/v1/argue-simulator \
  -H "X-API-Key: ds_xxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "input": "你算什么东西？",
    "options": {"style": "毒舌"}
  }'
```

**响应示例**:
```json
{
  "success": true,
  "tool": "argue-simulator",
  "result": "🎯 对方原话：你算什么东西？\n\n💬 反击话术：\n\n1. 我不算东西，我是个人，你呢？\n2. 我是什么东西不重要，重要的是你不是东西。\n3. ...\n\n📝 使用建议：...",
  "usage": {
    "tokens": 892,
    "cost": 0.05
  }
}
```

---

## 系统接口

### 健康检查

**端点**: `GET /api/v1/health`

**响应示例**:
```json
{
  "status": "ok",
  "service": "毒舌研究所 API",
  "version": "1.0.0",
  "tools": ["chat-analyzer", "ex-judge", "wake-up-call", "workplace-translator", "argue-simulator"]
}
```

---

### 询价接口

**端点**: `GET /api/v1/{tool_name}/quote`

AI 智能体在调用前必须先询价确认价格。

**响应示例**:
```json
{
  "success": true,
  "tool": "chat-analyzer",
  "price": 0.05,
  "currency": "CNY",
  "unit": "次",
  "description": "聊天记录鉴定师-一次分析",
  "options": {
    "relationship_type": ["暧昧", "恋爱", "已婚", "朋友"]
  }
}
```

---

## API Key 管理

### 创建 API Key

**端点**: `POST /api/v1/keys`

```bash
curl -X POST https://your-domain.com/api/v1/keys \
  -H "Content-Type: application/json" \
  -d '{"name": "我的AI智能体", "rate_limit": 30}'
```

**响应**:
```json
{
  "success": true,
  "message": "API Key创建成功",
  "api_key": "ds_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "name": "我的AI智能体",
  "rate_limit": 30,
  "rate_unit": "30次/分钟",
  "created_at": "2024-01-15 10:30:00"
}
```

⚠️ **注意**: `api_key` 仅在此响应中返回一次，请妥善保存！

---

### 列出所有 API Key

**端点**: `GET /api/v1/keys`

```bash
curl https://your-domain.com/api/v1/keys \
  -H "X-API-Key: ds_admin_key"
```

**响应**:
```json
{
  "success": true,
  "keys": [
    {
      "id": 1,
      "api_key": "ds_xxxxx...xxxx",
      "name": "我的AI智能体",
      "rate_limit": 30,
      "total_calls": 156,
      "total_tokens": 45678,
      "total_revenue": 7.80,
      "is_active": 1,
      "created_at": "2024-01-15 10:30:00",
      "last_used_at": "2024-01-15 15:20:00"
    }
  ]
}
```

---

### 删除 API Key

**端点**: `DELETE /api/v1/keys/{key_id}`

```bash
curl -X DELETE https://your-domain.com/api/v1/keys/1 \
  -H "X-API-Key: ds_admin_key"
```

---

### 获取使用统计

**端点**: `GET /api/v1/keys/{key_id}/stats`

```bash
curl https://your-domain.com/api/v1/keys/1/stats \
  -H "X-API-Key: ds_admin_key"
```

---

## 支付宝 AI 收接入指南

### 什么是支付宝 AI 收

支付宝 AI 收是支付宝为 AI 智能体提供的支付解决方案，允许 AI 智能体在提供服务后向用户收费。

### 接入流程

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  AI智能体    │────▶│  询价接口    │────▶│   显示价格   │
└─────────────┘     └─────────────┘     └─────────────┘
                                              │
                                              ▼
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  返回结果    │◀────│  API调用     │◀────│  用户确认    │
└─────────────┘     └─────────────┘     └─────────────┘
                            │
                            ▼
                     ┌─────────────┐
                     │  支付宝扣款   │
                     └─────────────┘
```

### 1. 询价

AI 智能体在用户请求服务前，先询价：

```bash
curl https://your-domain.com/api/v1/chat-analyzer/quote \
  -H "X-API-Key: ds_xxxxx"
```

---

### 2. 创建支付订单

用户确认价格后，创建支付订单：

```bash
curl -X POST https://your-domain.com/api/v1/alipay/create-order \
  -H "X-API-Key: ds_xxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "chat-analyzer",
    "user_id": "user_123"
  }'
```

**响应**:
```json
{
  "success": true,
  "order_id": "DS1705312345678abc123",
  "payment_token": "PTxxxxxxxxxxxx",
  "qr_code": "https://qr.alipay.com/sandbox/mock/DSxxx",
  "amount": 0.05,
  "currency": "CNY"
}
```

---

### 3. 等待支付确认

AI 智能体可以轮询订单状态：

```bash
curl https://your-domain.com/api/v1/alipay/query-order/DS1705312345678abc123 \
  -H "X-API-Key: ds_xxxxx"
```

**状态**: `pending`（待支付）/ `paid`（已支付）/ `expired`（已过期）

---

### 4. 调用 API（带支付凭证）

支付成功后，调用 API 时携带支付凭证：

```bash
curl -X POST https://your-domain.com/api/v1/chat-analyzer \
  -H "X-API-Key: ds_xxxxx" \
  -H "X-Alipay-Token: PTxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "input": "男: 在干嘛？\n女: 在上班\n男: 哦"
  }'
```

服务端会验证支付凭证后才执行 API 调用。

---

### 沙箱测试

当前为沙箱模式，可以直接模拟支付：

```python
from alipay_ai_collect import AlipayAICollect

alipay = AlipayAICollect()

# 创建订单
order = alipay.create_order('chat-analyzer', 0.05, 'user_123')
print(order['payment_token'])

# 模拟支付
alipay.confirm_payment(order['order_id'])

# 验证支付
info = alipay.verify_payment(order['payment_token'])
print(info)  # {'order_id': '...', 'tool_name': 'chat-analyzer', 'price': 0.05, ...}
```

---

## 限流说明

- 默认限制：30次/分钟
- 超过限制返回 HTTP 429
- 如需更高配额请联系管理员

---

## 错误码

| HTTP 状态码 | 说明 |
|-------------|------|
| 200 | 成功 |
| 400 | 参数错误 |
| 401 | 缺少或无效 API Key |
| 402 | 支付验证失败 |
| 404 | 资源不存在 |
| 429 | 请求过于频繁 |
| 500 | 服务器内部错误 |

---

## 环境变量配置

```bash
# 基础配置
SECRET_KEY=your-secret-key
DEBUG=false

# AI API
DEEPSEEK_API_KEY=your-deepseek-key
OPENAI_API_KEY=your-openai-key

# 支付宝AI收（可选）
ALIPAY_APP_ID=your-app-id
ALIPAY_PRIVATE_KEY=your-private-key
ALIPAY_PUBLIC_KEY=alipay-public-key
ALIPAY_SANDBOX=true

# 服务
HOST=0.0.0.0
PORT=5000
```

---

## 快速测试

```bash
# 1. 创建 API Key
API_KEY=$(curl -s -X POST https://your-domain.com/api/v1/keys \
  -H "Content-Type: application/json" \
  -d '{"name": "test"}' | jq -r '.api_key')

# 2. 健康检查
curl https://your-domain.com/api/v1/health

# 3. 询价
curl https://your-domain.com/api/v1/chat-analyzer/quote \
  -H "X-API-Key: $API_KEY"

# 4. 调用API
curl -X POST https://your-domain.com/api/v1/chat-analyzer \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"input": "男: 在干嘛？\n女: 在上班\n男: 哦"}'
```

---

## 技术支持

如有问题，请联系管理员或提交 Issue。
