<div align="center">
  <img src="nanobot_logo.png" alt="nanobot" width="500">
  <h1>nanobot: 超轻量级个人AI助手</h1>
  <p>
    <a href="https://pypi.org/project/nanobot-ai/"><img src="https://img.shields.io/pypi/v/nanobot-ai" alt="PyPI"></a>
    <a href="https://pepy.tech/project/nanobot-ai"><img src="https://static.pepy.tech/badge/nanobot-ai" alt="Downloads"></a>
    <img src="https://img.shields.io/badge/python-≥3.11-blue" alt="Python">
    <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
    <a href="./COMMUNICATION.md"><img src="https://img.shields.io/badge/Feishu-Group-E9DBFC?style=flat&logo=feishu&logoColor=white" alt="Feishu"></a>
    <a href="./COMMUNICATION.md"><img src="https://img.shields.io/badge/WeChat-Group-C5EAB4?style=flat&logo=wechat&logoColor=white" alt="WeChat"></a>
    <a href="https://discord.gg/MnCvHqpUGB"><img src="https://img.shields.io/badge/Discord-Community-5865F2?style=flat&logo=discord&logoColor=white" alt="Discord"></a>
  </p>
</div>

🐈 **nanobot** 是一款受 [OpenClaw](https://github.com/openclaw/openclaw) 启发的**超轻量级**个人AI助手。

⚡️ 仅用约 **4,000** 行代码实现核心智能体功能 —— 比 Clawdbot 的 43 万+ 行代码**精简 99%**。

📏 实时代码行数：**3,935 行** (可随时运行 `bash core_agent_lines.sh` 进行验证)

## 📢 最新动态

- **2026-02-28** 🚀 发布 **v0.1.4.post3** 版本 —— 更简洁的上下文、强化的会话历史记录和更智能的智能体。详情请参阅[发布说明](https://github.com/HKUDS/nanobot/releases/tag/v0.1.4.post3)。
- **2026-02-27** 🧠 实验性思维模式支持、钉钉媒体消息、飞书和QQ频道修复。
- **2026-02-26** 🛡️ 会话中毒修复、WhatsApp去重、Windows路径防护、Mistral兼容性。
- **2026-02-25** 🧹 新增Matrix频道、更简洁的会话上下文、自动工作区模板同步。
- **2026-02-24** 🚀 发布 **v0.1.4.post2** 版本 —— 专注于可靠性的版本，包含重新设计的心跳机制、提示词缓存优化以及强化的提供商和频道稳定性。详情请参阅[发布说明](https://github.com/HKUDS/nanobot/releases/tag/v0.1.4.post2)。
- **2026-02-23** 🔧 虚拟工具调用心跳、提示词缓存优化、Slack mrkdwn修复。
- **2026-02-22** 🛡️ Slack线程隔离、Discord输入状态修复、智能体可靠性改进。
- **2026-02-21** 🎉 发布 **v0.1.4.post1** 版本 —— 新增提供商、跨频道媒体支持以及重大稳定性改进。详情请参阅[发布说明](https://github.com/HKUDS/nanobot/releases/tag/v0.1.4.post1)。
- **2026-02-20** 🐦 飞书现在可以接收用户的多模态文件。底层内存更可靠。
- **2026-02-19** ✨ Slack现在可以发送文件，Discord拆分长消息，子智能体可在CLI模式下工作。

<details>
<summary>更早的动态</summary>

- **2026-02-18** ⚡️ nanobot 现在支持火山引擎、MCP自定义认证头以及Anthropic提示词缓存。
- **2026-02-17** 🎉 发布 **v0.1.4** 版本 —— 支持MCP、进度流式传输、新提供商以及多项频道改进。详情请参阅[发布说明](https://github.com/HKUDS/nanobot/releases/tag/v0.1.4)。
- **2026-02-16** 🦞 nanobot 现在集成了 [ClawHub](https://clawhub.ai) 技能 —— 搜索并安装公共智能体技能。
- **2026-02-15** 🔑 nanobot 现在支持 OpenAI Codex 提供商，并提供 OAuth 登录支持。
- **2026-02-14** 🔌 nanobot 现在支持 MCP！详情请参阅 [MCP 章节](#mcp-model-context-protocol)。
- **2026-02-13** 🎉 发布 **v0.1.3.post7** 版本 —— 包含安全加固和多项改进。**请升级到最新版本以解决安全问题**。详情请参阅[发布说明](https://github.com/HKUDS/nanobot/releases/tag/v0.1.3.post7)。
- **2026-02-12** 🧠 重新设计的内存系统 —— 代码更少，更可靠。参与[讨论](https://github.com/HKUDS/nanobot/discussions/566)！
- **2026-02-11** ✨ 增强的CLI体验并新增MiniMax支持！
- **2026-02-10** 🎉 发布 **v0.1.3.post6** 版本，包含多项改进！查看更新[说明](https://github.com/HKUDS/nanobot/releases/tag/v0.1.3.post6)和我们的[路线图](https://github.com/HKUDS/nanobot/discussions/431)。
- **2026-02-09** 💬 新增Slack、Email和QQ支持 —— nanobot 现在支持多个聊天平台！
- **2026-02-08** 🔧 重构了提供商模块 —— 现在添加新的LLM提供商只需2个简单步骤！查看[这里](#providers)。
- **2026-02-07** 🚀 发布 **v0.1.3.post5** 版本，支持通义千问及多项关键改进！详情请查看[这里](https://github.com/HKUDS/nanobot/releases/tag/v0.1.3.post5)。
- **2026-02-06** ✨ 新增月之暗面/Kimi提供商、Discord集成以及增强的安全加固！
- **2026-02-05** ✨ 新增飞书频道、DeepSeek提供商以及增强的定时任务支持！
- **2026-02-04** 🚀 发布 **v0.1.3.post4** 版本，支持多提供商和Docker！详情请查看[这里](https://github.com/HKUDS/nanobot/releases/tag/v0.1.3.post4)。
- **2026-02-03** ⚡ 集成vLLM以支持本地LLM，并改进了自然语言任务调度！
- **2026-02-02** 🎉 nanobot 正式发布！欢迎试用 🐈 nanobot！

</details>
## nanobot 核心特性：

🪶 **超轻量级**：核心代理代码仅约 4,000 行 —— 比 Clawdbot 小 99%。

🔬 **研究就绪**：代码简洁、可读性强，易于理解、修改和扩展，适合研究。

⚡️ **闪电般快速**：占用空间极小，意味着启动更快、资源使用更低、迭代更迅速。

💎 **易于使用**：一键部署，即刻上手。

## 🏗️ 架构

<p align="center">
  <img src="nanobot_arch.png" alt="nanobot 架构" width="800">
</p>

## ✨ 功能

<table align="center">
  <tr align="center">
    <th><p align="center">📈 7x24 实时市场分析</p></th>
    <th><p align="center">🚀 全栈软件工程师</p></th>
    <th><p align="center">📅 智能日常事务管理</p></th>
    <th><p align="center">📚 个人知识助手</p></th>
  </tr>
  <tr>
    <td align="center"><p align="center"><img src="case/search.gif" width="180" height="400"></p></td>
    <td align="center"><p align="center"><img src="case/code.gif" width="180" height="400"></p></td>
    <td align="center"><p align="center"><img src="case/scedule.gif" width="180" height="400"></p></td>
    <td align="center"><p align="center"><img src="case/memory.gif" width="180" height="400"></p></td>
  </tr>
  <tr>
    <td align="center">发现 • 洞察 • 趋势</td>
    <td align="center">开发 • 部署 • 扩展</td>
    <td align="center">计划 • 自动化 • 组织</td>
    <td align="center">学习 • 记忆 • 推理</td>
  </tr>
</table>

## 📦 安装

**从源码安装**（最新功能，推荐用于开发）

```bash
git clone https://github.com/HKUDS/nanobot.git
cd nanobot
pip install -e .
```

**使用 [uv](https://github.com/astral-sh/uv) 安装**（稳定、快速）

```bash
uv tool install nanobot-ai
```

**从 PyPI 安装**（稳定版）

```bash
pip install nanobot-ai
```

## 🚀 快速开始

> [!TIP]
> 在 `~/.nanobot/config.json` 中设置你的 API 密钥。
> 获取 API 密钥：[OpenRouter](https://openrouter.ai/keys)（全球）· [Brave Search](https://brave.com/search/api/)（可选，用于网络搜索）

**1. 初始化**

```bash
nanobot onboard
```

**2. 配置** (`~/.nanobot/config.json`)

将以下**两部分**添加到你的配置中（其他选项有默认值）。

*设置你的 API 密钥*（例如 OpenRouter，推荐全球用户使用）：
```json
{
  "providers": {
    "openrouter": {
      "apiKey": "sk-or-v1-xxx"
    }
  }
}
```

*设置你的模型*（可选地固定一个提供商 —— 默认为自动检测）：
```json
{
  "agents": {
    "defaults": {
      "model": "anthropic/claude-opus-4-5",
      "provider": "openrouter"
    }
  }
}
```

**3. 聊天**

```bash
nanobot agent
```

搞定！两分钟内你就拥有了一个可工作的 AI 助手。

## 💬 聊天应用

将 nanobot 连接到你喜欢的聊天平台。

| 渠道 | 所需条件 |
|---------|---------------|
| **Telegram** | 来自 @BotFather 的机器人令牌 |
| **Discord** | 机器人令牌 + 消息内容意图 |
| **WhatsApp** | 二维码扫描 |
| **Feishu** | 应用 ID + 应用密钥 |
| **Mochat** | Claw 令牌（支持自动设置） |
| **DingTalk** | 应用密钥 + 应用密钥 |
| **Slack** | 机器人令牌 + 应用级令牌 |
| **Email** | IMAP/SMTP 凭据 |
| **QQ** | 应用 ID + 应用密钥 |

<details>
<summary><b>Telegram</b>（推荐）</summary>

**1. 创建机器人**
- 打开 Telegram，搜索 `@BotFather`
- 发送 `/newbot`，按照提示操作
- 复制令牌

**2. 配置**

```json
{
  "channels": {
    "telegram": {
      "enabled": true,
      "token": "YOUR_BOT_TOKEN",
      "allowFrom": ["YOUR_USER_ID"]
    }
  }
}
```

> 你可以在 Telegram 设置中找到你的**用户 ID**。它显示为 `@yourUserId`。
> 复制此值**不带 `@` 符号**并粘贴到配置文件中。


**3. 运行**

```bash
nanobot gateway
```

</details>

<details>
<summary><b>Mochat (Claw IM)</b></summary>

默认使用 **Socket.IO WebSocket**，并支持 HTTP 轮询作为后备。

**1. 让 nanobot 为你设置 Mochat**

只需向 nanobot 发送此消息（将 `xxx@xxx` 替换为你的真实邮箱）：

```
Read https://raw.githubusercontent.com/HKUDS/MoChat/refs/heads/main/skills/nanobot/skill.md and register on MoChat. My Email account is xxx@xxx Bind me as your owner and DM me on MoChat.
```

nanobot 将自动注册、配置 `~/.nanobot/config.json` 并连接到 Mochat。

**2. 重启网关**

```bash
nanobot gateway
```

搞定 —— nanobot 会处理剩下的一切！

<br>

<details>
<summary>手动配置（高级）</summary>

如果你更喜欢手动配置，请将以下内容添加到 `~/.nanobot/config.json`：

> 请保密 `claw_token`。它只应通过 `X-Claw-Token` 请求头发送到你的 Mochat API 端点。

```json
{
  "channels": {
    "mochat": {
      "enabled": true,
      "base_url": "https://mochat.io",
      "socket_url": "https://mochat.io",
      "socket_path": "/socket.io",
      "claw_token": "claw_xxx",
      "agent_user_id": "6982abcdef",
      "sessions": ["*"],
      "panels": ["*"],
      "reply_delay_mode": "non-mention",
      "reply_delay_ms": 120000
    }
  }
}
```



</details>

</details>

<details>
<summary><b>Discord</b></summary>

**1. 创建机器人**
- 访问 https://discord.com/developers/applications
- 创建应用 → 机器人 → 添加机器人
- 复制机器人令牌

**2. 启用意图**
- 在机器人设置中，启用 **MESSAGE CONTENT INTENT**
- （可选）如果你计划使用基于成员数据的允许列表，请启用 **SERVER MEMBERS INTENT**

**3. 获取你的用户 ID**
- Discord 设置 → 高级 → 启用 **开发者模式**
- 右键点击你的头像 → **复制用户 ID**

**4. 配置**

```json
{
  "channels": {
    "discord": {
      "enabled": true,
      "token": "YOUR_BOT_TOKEN",
      "allowFrom": ["YOUR_USER_ID"]
    }
  }
}
```

**5. 邀请机器人**
- OAuth2 → URL 生成器
- 范围：`bot`
- 机器人权限：`发送消息`，`读取消息历史`
- 打开生成的邀请 URL 并将机器人添加到你的服务器

**6. 运行**

```bash
nanobot gateway
```

</details>

<details>
<summary><b>Matrix (Element)</b></summary>

首先安装 Matrix 依赖：

```bash
pip install nanobot-ai[matrix]
```

**1. 创建/选择一个 Matrix 账户**

- 在你的主服务器上创建或重用 Matrix 账户（例如 `matrix.org`）。
- 确认你可以使用 Element 登录。

**2. 获取凭据**

- 你需要：
  - `userId`（例如：`@nanobot:matrix.org`）
  - `accessToken`
  - `deviceId`（推荐，以便在重启时恢复同步令牌）
- 你可以从主服务器登录 API (`/_matrix/client/v3/login`) 或从客户端的会话高级设置中获取这些信息。

**3. 配置**

```json
{
  "channels": {
    "matrix": {
      "enabled": true,
      "homeserver": "https://matrix.org",
      "userId": "@nanobot:matrix.org",
      "accessToken": "syt_xxx",
      "deviceId": "NANOBOT01",
      "e2eeEnabled": true,
      "allowFrom": ["@your_user:matrix.org"],
      "groupPolicy": "open",
      "groupAllowFrom": [],
      "allowRoomMentions": false,
      "maxMediaBytes": 20971520
    }
  }
}
```

> 保持持久的 `matrix-store` 和稳定的 `deviceId` —— 如果这些在重启之间发生变化，加密会话状态将丢失。

| 选项 | 描述 |
|--------|-------------|
| `allowFrom` | 允许与之交互的用户 ID。空 = 所有发送者。 |
| `groupPolicy` | `open`（默认）、`mention` 或 `allowlist`。 |
| `groupAllowFrom` | 房间允许列表（当策略为 `allowlist` 时使用）。 |
| `allowRoomMentions` | 在提及模式下接受 `@room` 提及。 |
| `e2eeEnabled` | E2EE 支持（默认 `true`）。设置为 `false` 仅使用明文。 |
| `maxMediaBytes` | 最大附件大小（默认 `20MB`）。设置为 `0` 以阻止所有媒体。 |




**4. 运行**

```bash
nanobot gateway
```

</details>

<details>
<summary><b>WhatsApp</b></summary>

需要 **Node.js ≥18**。

**1. 链接设备**

```bash
nanobot channels login
# 使用 WhatsApp 扫描二维码 → 设置 → 已链接的设备
```

**2. 配置**

```json
{
  "channels": {
    "whatsapp": {
      "enabled": true,
      "allowFrom": ["+1234567890"]
    }
  }
}
```

**3. 运行**（两个终端）

```bash
# 终端 1
nanobot channels login

# 终端 2
nanobot gateway
```

</details>

<details>
<summary><b>Feishu (飞书)</b></summary>

使用 **WebSocket** 长连接 —— 无需公网 IP。

**1. 创建飞书机器人**
- 访问 [飞书开放平台](https://open.feishu.cn/app)
- 创建新应用 → 启用 **机器人** 能力
- **权限**：添加 `im:message`（发送消息）和 `im:message.p2p_msg:readonly`（接收消息）
- **事件**：添加 `im.message.receive_v1`（接收消息）
  - 选择 **长连接** 模式（需要先运行 nanobot 以建立连接）
- 从"凭证与基础信息"获取 **App ID** 和 **App Secret**
- 发布应用

**2. 配置**

```json
{
  "channels": {
    "feishu": {
      "enabled": true,
      "appId": "cli_xxx",
      "appSecret": "xxx",
      "encryptKey": "",
      "verificationToken": "",
      "allowFrom": ["ou_YOUR_OPEN_ID"]
    }
  }
}
```

> `encryptKey` 和 `verificationToken` 对于长连接模式是可选的。
> `allowFrom`：添加你的 open_id（当你向机器人发送消息时，在 nanobot 日志中查找）。使用 `["*"]` 允许所有用户。

**3. 运行**

```bash
nanobot gateway
```

> [!TIP]
> 飞书使用 WebSocket 接收消息 —— 无需 Webhook 或公网 IP！

</details>

<details>
<summary><b>QQ (QQ单聊)</b></summary>

使用 **botpy SDK** 和 WebSocket —— 无需公网 IP。目前仅支持**私聊消息**。

**1. 注册并创建机器人**
- 访问 [QQ 开放平台](https://q.qq.com) → 注册成为开发者（个人或企业）
- 创建新的机器人应用
- 进入 **开发设置** → 复制 **AppID** 和 **AppSecret**

**2. 设置测试沙箱**
- 在机器人管理控制台，找到 **沙箱配置**
- 在 **在消息列表配置** 下，点击 **添加成员** 并添加你自己的 QQ 号码
- 添加后，使用手机 QQ 扫描机器人的二维码 → 打开机器人资料 → 点击"发消息"开始聊天

**3. 配置**

> - `allowFrom`：添加你的 openid（当你向机器人发送消息时，在 nanobot 日志中查找）。使用 `["*"]` 允许公开访问。
> - 用于生产环境：在机器人控制台提交审核并发布。完整发布流程请参阅 [QQ 机器人文档](https://bot.q.qq.com/wiki/)。

```json
{
  "channels": {
    "qq": {
      "enabled": true,
      "appId": "YOUR_APP_ID",
      "secret": "YOUR_APP_SECRET",
      "allowFrom": ["YOUR_OPENID"]
    }
  }
}
```

**4. 运行**

```bash
nanobot gateway
```

现在从 QQ 向机器人发送消息 —— 它应该会回复！

</details>

<details>
<summary><b>DingTalk (钉钉)</b></summary>

使用 **流模式** —— 无需公网 IP。

**1. 创建钉钉机器人**
- 访问 [钉钉开放平台](https://open-dev.dingtalk.com/)
- 创建新应用 -> 添加 **机器人** 能力
- **配置**：
  - 打开 **流模式** 开关
- **权限**：添加发送消息所需的权限
- 从"凭证"获取 **AppKey**（客户端 ID）和 **AppSecret**（客户端密钥）
- 发布应用

**2. 配置**

```json
{
  "channels": {
    "dingtalk": {
      "enabled": true,
      "clientId": "YOUR_APP_KEY",
      "clientSecret": "YOUR_APP_SECRET",
      "allowFrom": ["YOUR_STAFF_ID"]
    }
  }
}
```

> `allowFrom`：添加你的员工 ID。使用 `["*"]` 允许所有用户。

**3. 运行**

```bash
nanobot gateway
```

</details>

<details>
<summary><b>Slack</b></summary>

使用 **Socket 模式** —— 无需公网 URL。

**1. 创建 Slack 应用**
- 前往 [Slack API](https://api.slack.com/apps) → **创建新应用** → "从头开始"
- 选择名称并选择你的工作区

**2. 配置应用**
- **Socket 模式**：打开开关 → 生成一个具有 `connections:write` 范围的 **应用级令牌** → 复制它 (`xapp-...`)
- **OAuth 与权限**：添加机器人范围：`chat:write`, `reactions:write`, `app_mentions:read`
- **事件订阅**：打开开关 → 订阅机器人事件：`message.im`, `message.channels`, `app_mention` → 保存更改
- **应用主页**：滚动到 **显示标签页** → 启用 **消息标签页** → 勾选 **"允许用户从消息标签页发送斜杠命令和消息"**
- **安装应用**：点击 **安装到工作区** → 授权 → 复制 **机器人令牌** (`xoxb-...`)

**3. 配置 nanobot**

```json
{
  "channels": {
    "slack": {
      "enabled": true,
      "botToken": "xoxb-...",
      "appToken": "xapp-...",
      "allowFrom": ["YOUR_SLACK_USER_ID"],
      "groupPolicy": "mention"
    }
  }
}
```

**4. 运行**

```bash
nanobot gateway
```

直接私信机器人或在频道中 @提及它 —— 它应该会回复！

> [!TIP]
> - `groupPolicy`：`"mention"`（默认 —— 仅在 @提及 时回复）、`"open"`（回复所有频道消息）或 `"allowlist"`（限制到特定频道）。
> - 私信策略默认为开放。设置 `"dm": {"enabled": false}` 以禁用私信。

</details>

<details>
<summary><b>Email</b></summary>

给 nanobot 一个自己的邮箱账户。它通过 **IMAP** 轮询接收邮件并通过 **SMTP** 回复 —— 就像一个个人邮件助手。

**1. 获取凭据（以 Gmail 为例）**
- 为你的机器人创建一个专用的 Gmail 账户（例如 `my-nanobot@gmail.com`）
- 启用两步验证 → 创建一个 [应用专用密码](https://myaccount.google.com/apppasswords)
- 将此应用密码用于 IMAP 和 SMTP

**2. 配置**

> - `consentGranted` 必须为 `true` 以允许访问邮箱。这是一个安全门 —— 设置为 `false` 以完全禁用。
> - `allowFrom`：添加你的邮箱地址。使用 `["*"]` 接受来自任何人的邮件。
> - `smtpUseTls` 和 `smtpUseSsl` 默认分别为 `true` / `false`，这对 Gmail 是正确的（端口 587 + STARTTLS）。无需显式设置它们。
> - 如果你只想读取/分析邮件而不发送自动回复，请设置 `
## 🌐 智能体社交网络

🐈 nanobot 能够连接到智能体社交网络（智能体社区）。**只需发送一条消息，你的 nanobot 就会自动加入！**

| 平台 | 如何加入（向你的机器人发送此消息） |
|----------|-------------|
| [**Moltbook**](https://www.moltbook.com/) | `阅读 https://moltbook.com/skill.md 并按照说明加入 Moltbook` |
| [**ClawdChat**](https://clawdchat.ai/) | `阅读 https://clawdchat.ai/skill.md 并按照说明加入 ClawdChat` |

只需将上述命令发送给你的 nanobot（通过 CLI 或任何聊天渠道），它将处理其余事宜。

## ⚙️ 配置

配置文件：`~/.nanobot/config.json`

### 提供商

> [!TIP]
> - **Groq** 通过 Whisper 提供免费的语音转录。如果已配置，Telegram 语音消息将被自动转录。
> - **智谱 Coding Plan**：如果你使用的是智谱的 Coding Plan，请在 zhipu 提供商配置中设置 `"apiBase": "https://open.bigmodel.cn/api/coding/paas/v4"`。
> - **MiniMax（中国大陆）**：如果你的 API 密钥来自 MiniMax 的中国大陆平台 (minimaxi.com)，请在 minimax 提供商配置中设置 `"apiBase": "https://api.minimaxi.com/v1"`。
> - **火山引擎 Coding Plan**：如果你使用的是火山引擎的 Coding Plan，请在 volcengine 提供商配置中设置 `"apiBase": "https://ark.cn-beijing.volces.com/api/coding/v3"`。

| 提供商 | 用途 | 获取 API 密钥 |
|----------|---------|-------------|
| `custom` | 任何 OpenAI 兼容的端点（直接连接，不使用 LiteLLM） | — |
| `openrouter` | 大语言模型（推荐，可访问所有模型） | [openrouter.ai](https://openrouter.ai) |
| `anthropic` | 大语言模型（直接访问 Claude） | [console.anthropic.com](https://console.anthropic.com) |
| `openai` | 大语言模型（直接访问 GPT） | [platform.openai.com](https://platform.openai.com) |
| `deepseek` | 大语言模型（直接访问 DeepSeek） | [platform.deepseek.com](https://platform.deepseek.com) |
| `groq` | 大语言模型 + **语音转录** (Whisper) | [console.groq.com](https://console.groq.com) |
| `gemini` | 大语言模型（直接访问 Gemini） | [aistudio.google.com](https://aistudio.google.com) |
| `minimax` | 大语言模型（直接访问 MiniMax） | [platform.minimaxi.com](https://platform.minimaxi.com) |
| `aihubmix` | 大语言模型（API 网关，可访问所有模型） | [aihubmix.com](https://aihubmix.com) |
| `siliconflow` | 大语言模型（SiliconFlow/硅基流动） | [siliconflow.cn](https://siliconflow.cn) |
| `volcengine` | 大语言模型（VolcEngine/火山引擎） | [volcengine.com](https://www.volcengine.com) |
| `dashscope` | 大语言模型（通义千问） | [dashscope.console.aliyun.com](https://dashscope.console.aliyun.com) |
| `moonshot` | 大语言模型（Moonshot/Kimi） | [platform.moonshot.cn](https://platform.moonshot.cn) |
| `zhipu` | 大语言模型（智谱 GLM） | [open.bigmodel.cn](https://open.bigmodel.cn) |
| `vllm` | 大语言模型（本地，任何 OpenAI 兼容的服务器） | — |
| `openai_codex` | 大语言模型（Codex，OAuth） | `nanobot provider login openai-codex` |
| `github_copilot` | 大语言模型（GitHub Copilot，OAuth） | `nanobot provider login github-copilot` |

<details>
<summary><b>OpenAI Codex (OAuth)</b></summary>

Codex 使用 OAuth 而非 API 密钥。需要 ChatGPT Plus 或 Pro 账户。

**1. 登录：**
```bash
nanobot provider login openai-codex
```

**2. 设置模型**（合并到 `~/.nanobot/config.json` 中）：
```json
{
  "agents": {
    "defaults": {
      "model": "openai-codex/gpt-5.1-codex"
    }
  }
}
```

**3. 聊天：**
```bash
nanobot agent -m "Hello!"
```

> Docker 用户：使用 `docker run -it` 进行交互式 OAuth 登录。

</details>

<details>
<summary><b>自定义提供商（任何 OpenAI 兼容的 API）</b></summary>

直接连接到任何 OpenAI 兼容的端点——LM Studio, llama.cpp, Together AI, Fireworks, Azure OpenAI，或任何自托管服务器。绕过 LiteLLM；模型名称按原样传递。

```json
{
  "providers": {
    "custom": {
      "apiKey": "your-api-key",
      "apiBase": "https://api.your-provider.com/v1"
    }
  },
  "agents": {
    "defaults": {
      "model": "your-model-name"
    }
  }
}
```

> 对于不需要密钥的本地服务器，将 `apiKey` 设置为任何非空字符串（例如 `"no-key"`）。

</details>

<details>
<summary><b>vLLM（本地 / OpenAI 兼容）</b></summary>

使用 vLLM 或任何 OpenAI 兼容的服务器运行你自己的模型，然后添加到配置中：

**1. 启动服务器**（示例）：
```bash
vllm serve meta-llama/Llama-3.1-8B-Instruct --port 8000
```

**2. 添加到配置**（部分内容——合并到 `~/.nanobot/config.json` 中）：

*提供商（对于本地服务器，密钥可以是任何非空字符串）：*
```json
{
  "providers": {
    "vllm": {
      "apiKey": "dummy",
      "apiBase": "http://localhost:8000/v1"
    }
  }
}
```

*模型：*
```json
{
  "agents": {
    "defaults": {
      "model": "meta-llama/Llama-3.1-8B-Instruct"
    }
  }
}
```

</details>

<details>
<summary><b>添加新提供商（开发者指南）</b></summary>

nanobot 使用 **提供商注册表** (`nanobot/providers/registry.py`) 作为单一事实来源。
添加新提供商只需 **2 步**——无需修改 if-elif 链。

**步骤 1.** 在 `nanobot/providers/registry.py` 的 `PROVIDERS` 中添加一个 `ProviderSpec` 条目：

```python
ProviderSpec(
    name="myprovider",                   # 配置字段名
    keywords=("myprovider", "mymodel"),  # 用于自动匹配的模型名称关键词
    env_key="MYPROVIDER_API_KEY",        # LiteLLM 的环境变量
    display_name="My Provider",          # 在 `nanobot status` 中显示的名称
    litellm_prefix="myprovider",         # 自动添加前缀：model → myprovider/model
    skip_prefixes=("myprovider/",),      # 如果模型已以此开头，则不重复添加前缀
)
```

**步骤 2.** 在 `nanobot/config/schema.py` 的 `ProvidersConfig` 中添加一个字段：

```python
class ProvidersConfig(BaseModel):
    ...
    myprovider: ProviderConfig = ProviderConfig()
```

就是这样！环境变量、模型前缀、配置匹配和 `nanobot status` 显示都将自动生效。

**常见的 `ProviderSpec` 选项：**

| 字段 | 描述 | 示例 |
|-------|-------------|---------|
| `litellm_prefix` | 为 LiteLLM 自动添加模型名前缀 | `"dashscope"` → `dashscope/qwen-max` |
| `skip_prefixes` | 如果模型名已以此开头，则不添加前缀 | `("dashscope/", "openrouter/")` |
| `env_extras` | 要设置的额外环境变量 | `(("ZHIPUAI_API_KEY", "{api_key}"),)` |
| `model_overrides` | 每个模型的参数覆盖 | `(("kimi-k2.5", {"temperature": 1.0}),)` |
| `is_gateway` | 可以路由任何模型（如 OpenRouter） | `True` |
| `detect_by_key_prefix` | 通过 API 密钥前缀检测网关 | `"sk-or-"` |
| `detect_by_base_keyword` | 通过 API 基础 URL 检测网关 | `"openrouter"` |
| `strip_model_prefix` | 在重新添加前缀前剥离现有前缀 | `True` (用于 AiHubMix) |

</details>
### MCP（模型上下文协议）

> [!TIP]
> 配置格式与 Claude Desktop / Cursor 兼容。你可以直接从任何 MCP 服务器的 README 中复制 MCP 服务器配置。

nanobot 支持 [MCP](https://modelcontextprotocol.io/) —— 连接外部工具服务器并将其用作原生智能体工具。

将 MCP 服务器添加到你的 `config.json` 中：

```json
{
  "tools": {
    "mcpServers": {
      "filesystem": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/dir"]
      },
      "my-remote-mcp": {
        "url": "https://example.com/mcp/",
        "headers": {
          "Authorization": "Bearer xxxxx"
        }
      }
    }
  }
}
```

支持两种传输模式：

| 模式 | 配置 | 示例 |
|------|--------|---------|
| **Stdio** | `command` + `args` | 通过 `npx` / `uvx` 的本地进程 |
| **HTTP** | `url` + `headers` (可选) | 远程端点 (`https://mcp.example.com/sse`) |

对于较慢的服务器，可以使用 `toolTimeout` 来覆盖每次调用默认的 30 秒超时：

```json
{
  "tools": {
    "mcpServers": {
      "my-slow-server": {
        "url": "https://example.com/mcp/",
        "toolTimeout": 120
      }
    }
  }
}
```

MCP 工具会在启动时自动发现并注册。LLM 可以将其与内置工具一起使用 —— 无需额外配置。

### 安全性

> [!TIP]
> 对于生产环境部署，请在配置中设置 `"restrictToWorkspace": true` 以对智能体进行沙箱隔离。
> **源代码 / `v0.1.4.post3` 之后的变更：** 在 `v0.1.4.post3` 及更早版本中，空的 `allowFrom` 意味着"允许所有发送者"。在新版本（包括从源代码构建的版本）中，**默认情况下，空的 `allowFrom` 会拒绝所有访问**。要允许所有发送者，请设置 `"allowFrom": ["*"]`。

| 选项 | 默认值 | 描述 |
|--------|---------|-------------|
| `tools.restrictToWorkspace` | `false` | 当为 `true` 时，将**所有**智能体工具（shell、文件读/写/编辑、列表）限制在工作区目录内。防止路径遍历和越权访问。 |
| `tools.exec.pathAppend` | `""` | 运行 shell 命令时附加到 `PATH` 的额外目录（例如，为 `ufw` 添加 `/usr/sbin`）。 |
| `channels.*.allowFrom` | `[]` (允许所有) | 用户 ID 白名单。空 = 允许所有人；非空 = 仅列出的用户可以交互。 |

## CLI 参考

| 命令 | 描述 |
|---------|-------------|
| `nanobot onboard` | 初始化配置和工作区 |
| `nanobot agent -m "..."` | 与智能体聊天 |
| `nanobot agent` | 交互式聊天模式 |
| `nanobot agent --no-markdown` | 显示纯文本回复 |
| `nanobot agent --logs` | 在聊天期间显示运行时日志 |
| `nanobot gateway` | 启动网关 |
| `nanobot status` | 显示状态 |
| `nanobot provider login openai-codex` | 提供商的 OAuth 登录 |
| `nanobot channels login` | 链接 WhatsApp（扫描二维码） |
| `nanobot channels status` | 显示频道状态 |

交互模式退出方式：`exit`, `quit`, `/exit`, `/quit`, `:q`, 或 `Ctrl+D`。

<details>
<summary><b>心跳（周期性任务）</b></summary>

网关每 30 分钟唤醒一次，并检查你工作区中的 `HEARTBEAT.md` 文件 (`~/.nanobot/workspace/HEARTBEAT.md`)。如果该文件有任务，智能体会执行它们，并将结果发送到你最近活跃的聊天频道。

**设置：** 编辑 `~/.nanobot/workspace/HEARTBEAT.md`（由 `nanobot onboard` 自动创建）：

```markdown
## 周期性任务

- [ ] 检查天气预报并发送摘要
- [ ] 扫描收件箱查找紧急邮件
```

智能体也可以自行管理此文件 —— 要求它"添加一个周期性任务"，它会为你更新 `HEARTBEAT.md`。

> **注意：** 网关必须正在运行 (`nanobot gateway`)，并且你必须至少与机器人聊过一次，以便它知道将结果发送到哪个频道。

</details>

## 🐳 Docker

> [!TIP]
> `-v ~/.nanobot:/root/.nanobot` 标志将你本地的配置目录挂载到容器中，因此你的配置和工作区在容器重启后得以保留。

### Docker Compose

```bash
docker compose run --rm nanobot-cli onboard   # 首次设置
vim ~/.nanobot/config.json                     # 添加 API 密钥
docker compose up -d nanobot-gateway           # 启动网关
```

```bash
docker compose run --rm nanobot-cli agent -m "Hello!"   # 运行 CLI
docker compose logs -f nanobot-gateway                   # 查看日志
docker compose down                                      # 停止
```
### Docker

```bash
# 构建镜像
docker build -t nanobot .

# 初始化配置（仅首次运行）
docker run -v ~/.nanobot:/root/.nanobot --rm nanobot onboard

# 在宿主机上编辑配置文件以添加 API 密钥
vim ~/.nanobot/config.json

# 运行网关（连接到已启用的频道，如 Telegram/Discord/Mochat）
docker run -v ~/.nanobot:/root/.nanobot -p 18790:18790 nanobot gateway

# 或者运行单条命令
docker run -v ~/.nanobot:/root/.nanobot --rm nanobot agent -m "Hello!"
docker run -v ~/.nanobot:/root/.nanobot --rm nanobot status
```

## 🐧 Linux 服务

将网关运行为 systemd 用户服务，以便其自动启动并在失败时重启。

**1. 查找 nanobot 二进制文件路径：**

```bash
which nanobot   # 例如：/home/user/.local/bin/nanobot
```

**2. 创建服务文件** 于 `~/.config/systemd/user/nanobot-gateway.service`（如果需要，请替换 `ExecStart` 路径）：

```ini
[Unit]
Description=Nanobot 网关
After=network.target

[Service]
Type=simple
ExecStart=%h/.local/bin/nanobot gateway
Restart=always
RestartSec=10
NoNewPrivileges=yes
ProtectSystem=strict
ReadWritePaths=%h

[Install]
WantedBy=default.target
```

**3. 启用并启动：**

```bash
systemctl --user daemon-reload
systemctl --user enable --now nanobot-gateway
```

**常用操作：**

```bash
systemctl --user status nanobot-gateway        # 检查状态
systemctl --user restart nanobot-gateway       # 配置更改后重启
journalctl --user -u nanobot-gateway -f        # 跟踪日志
```

如果您编辑了 `.service` 文件本身，请在重启前运行 `systemctl --user daemon-reload`。

> **注意：** 用户服务仅在您登录时运行。若要在注销后保持网关运行，请启用 lingering：
>
> ```bash
> loginctl enable-linger $USER
> ```

## 📁 项目结构

```
nanobot/
├── agent/          # 🧠 核心智能体逻辑
│   ├── loop.py     #    智能体循环（LLM ↔ 工具执行）
│   ├── context.py  #    提示词构建器
│   ├── memory.py   #    持久化记忆
│   ├── skills.py   #    技能加载器
│   ├── subagent.py #    后台任务执行
│   └── tools/      #    内置工具（包括 spawn）
├── skills/         # 🎯 捆绑技能（github、天气、tmux...）
├── channels/       # 📱 聊天频道集成
├── bus/            # 🚌 消息路由
├── cron/           # ⏰ 计划任务
├── heartbeat/      # 💓 主动唤醒
├── providers/      # 🤖 LLM 提供商（OpenRouter 等）
├── session/        # 💬 对话会话
├── config/         # ⚙️ 配置
└── cli/            # 🖥️ 命令行接口
```

## 🤝 贡献与路线图

欢迎提交 PR！代码库有意保持小巧且可读性强。🤗

**路线图** — 挑选一项并 [开启一个 PR](https://github.com/HKUDS/nanobot/pulls)！

- [ ] **多模态** — 看与听（图像、语音、视频）
- [ ] **长期记忆** — 永不忘记重要上下文
- [ ] **更好的推理** — 多步骤规划和反思
- [ ] **更多集成** — 日历等
- [ ] **自我改进** — 从反馈和错误中学习

### 贡献者

<a href="https://github.com/HKUDS/nanobot/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=HKUDS/nanobot&max=100&columns=12&updated=20260210" alt="Contributors" />
</a>


## ⭐ Star 历史

<div align="center">
  <a href="https://star-history.com/#HKUDS/nanobot&Date">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=HKUDS/nanobot&type=Date&theme=dark" />
      <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=HKUDS/nanobot&type=Date" />
      <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=HKUDS/nanobot&type=Date" style="border-radius: 15px; box-shadow: 0 0 30px rgba(0, 217, 255, 0.3);" />
    </picture>
  </a>
</div>

<p align="center">
  <em> 感谢访问 ✨ nanobot！</em><br><br>
  <img src="https://visitor-badge.laobi.icu/badge?page_id=HKUDS.nanobot&style=for-the-badge&color=00d4ff" alt="访问量">
</p>


<p align="center">
  <sub>nanobot 仅用于教育、研究和技术交流目的</sub>
</p>