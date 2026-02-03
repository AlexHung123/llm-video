# Telegram 迁移完成总结

## 🎯 项目修改概述

本项目已成功从**飞书（Lark/Feishu）**迁移到 **Telegram**，所有视频总结和动态通知现在将通过 Telegram Bot 推送。

## ✅ 已完成的修改

### 1. 新增文件

#### `services/telegram_bot.py`
- 新的 Telegram 机器人服务模块
- 支持发送格式化消息（HTML 格式）
- 支持系统通知
- 自动处理长消息分段（Telegram 限制 4096 字符）
- 完全兼容原有的 `send_card_message` 接口

#### `docs/TELEGRAM_SETUP.md`
- 详细的 Telegram Bot 配置指南
- 包含创建 Bot、获取 Chat ID 的完整步骤
- 常见问题解答
- 安全建议

#### `docs/MIGRATION_TO_TELEGRAM.md`
- 从飞书迁移到 Telegram 的完整指南
- 功能对比表
- 迁移步骤
- 回滚方法

### 2. 修改的文件

#### `config.py`
- 添加 `TELEGRAM_CONFIG` 配置项
- 添加 `telegram_configured` 状态检查
- 保留飞书配置（向后兼容）

#### `main.py`
- 将 `FeishuBot` 替换为 `TelegramBot`
- 更新所有消息发送调用
- 更新启动通知文本

#### `services/__init__.py`
- 导出 `TelegramBot` 类

#### `services/monitor.py`
- 更新构造函数，支持 `telegram_bot` 参数
- 保持向后兼容（仍支持 `feishu_bot` 参数）

#### `services/ai_summary/service.py`
- 更新构造函数，支持 `telegram_bot` 参数
- 保持向后兼容（仍支持 `feishu_bot` 参数）

#### `env.example`
- 添加 Telegram 配置示例
- 标注飞书配置为"已弃用"

#### `README.md`
- 更新项目描述
- 更新功能特性
- 更新配置步骤
- 更新文档链接
- 更新项目结构
- 更新技术栈

## 📋 Telegram 配置要求

### 必需配置

在 `.env` 文件中添加以下配置：

```env
# Telegram 机器人配置
TELEGRAM_BOT_TOKEN=你的Bot Token
TELEGRAM_CHAT_ID=你的Chat ID
```

### 获取方法

1. **Bot Token**：
   - 在 Telegram 中搜索 `@BotFather`
   - 发送 `/newbot` 创建新机器人
   - 按提示操作，获取 Token

2. **Chat ID**：
   - 方法一：搜索 `@userinfobot`，发送消息获取
   - 方法二：搜索 `@get_id_bot`，发送消息获取
   - 方法三：使用 API 获取（详见文档）

详细步骤请查看：[docs/TELEGRAM_SETUP.md](./TELEGRAM_SETUP.md)

## 🔧 安装依赖

需要安装 Telegram Bot SDK：

```bash
uv add python-telegram-bot
```

或使用 pip：

```bash
pip install python-telegram-bot
```

## 🚀 使用方法

### 1. 配置环境变量

复制 `env.example` 为 `.env`，填入你的 Telegram 配置：

```bash
cp env.example .env
```

编辑 `.env` 文件：

```env
# Telegram 配置（必需）
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789

# AI 服务配置（必需）
AI_SERVICE=deepseek
AI_API_KEY=你的API密钥

# B站配置（可选）
SESSDATA=你的SESSDATA
bili_jct=你的bili_jct
# ... 其他B站配置
```

### 2. 测试配置

运行测试命令：

```bash
uv run python -c "from services.telegram_bot import TelegramBot; import asyncio; asyncio.run(TelegramBot().send_system_notification('INFO', '测试通知', '这是一条测试消息'))"
```

如果配置正确，你应该会在 Telegram 中收到一条测试消息。

### 3. 启动服务

```bash
# 开发/测试模式
uv run python main.py --mode monitor

# 服务模式（持续运行）
uv run python main.py --mode service

# Windows 服务（推荐）
install_service.bat  # 以管理员身份运行
net start AIVideoRobot
```

## 📊 功能对比

| 功能 | 飞书 | Telegram |
|------|------|----------|
| **配置难度** | ⚠️ 复杂 | ✅ 简单 |
| **配置步骤** | 创建应用、配置权限、创建卡片模板 | 创建 Bot、获取 Chat ID |
| **消息格式** | 卡片模板 | HTML/Markdown |
| **图片支持** | 需要上传 | 直接 URL |
| **消息推送** | 快 | 非常快 |
| **跨平台** | 好 | 优秀 |
| **费用** | 免费（有限制） | 完全免费 |
| **隐私** | 一般 | 端到端加密 |

## 🔄 向后兼容性

- ✅ 代码同时支持飞书和 Telegram
- ✅ 如果配置了 Telegram，将优先使用 Telegram
- ✅ 如果只配置了飞书，仍可正常工作
- ✅ 监控状态文件不受影响

## 📝 消息格式示例

### Telegram 消息格式

```
🎬 哔哩哔哩
👤 博主名称
──────────────────────────────

📌 核心观点
- 要点1
- 要点2

💡 关键亮点
这是总结内容...

🔗 查看原视频
```

### 系统通知格式

```
✅ INFO

机器人启动成功

机器人已成功启动

初始化状态:
- Telegram 机器人: ✅
- AI总结服务: ✅
- 监控服务: 待启动

──────────────────────────────
⏰ 2026-02-03 14:39:47
```

## 🛠️ 技术实现

### 核心类：`TelegramBot`

```python
class TelegramBot:
    """Telegram 机器人客户端"""
    
    async def send_message(self, influencer, platform, content):
        """发送格式化消息"""
        
    async def send_card_message(self, influencer, platform, content):
        """兼容原 Feishu 接口"""
        
    async def send_system_notification(self, level, title, content):
        """发送系统通知"""
```

### Markdown 转 HTML

自动将 Markdown 格式转换为 Telegram 支持的 HTML：

- `**粗体**` → `<b>粗体</b>`
- `*斜体*` → `<i>斜体</i>`
- `` `代码` `` → `<code>代码</code>`
- `[链接](URL)` → `<a href="URL">链接</a>`

### 长消息处理

自动检测消息长度，超过 4096 字符时自动分段发送。

## ⚠️ 注意事项

1. **网络要求**：
   - 如果在中国大陆，可能需要代理访问 Telegram
   - 确保服务器能够访问 `api.telegram.org`

2. **Bot Token 安全**：
   - 不要将 Token 提交到代码仓库
   - 不要分享 Token 给他人
   - 如果泄露，立即使用 `/revoke` 命令撤销

3. **消息限制**：
   - 单条消息最长 4096 字符
   - 已自动处理分段发送

4. **Chat ID**：
   - 个人 Chat ID 是正数
   - 群组 Chat ID 是负数（以 `-100` 开头）

## 📚 相关文档

- [Telegram 配置指南](./TELEGRAM_SETUP.md) - 详细配置步骤
- [迁移指南](./MIGRATION_TO_TELEGRAM.md) - 从飞书迁移
- [AI 总结服务配置](./AI_SUMMARY_SETUP.md) - AI 服务配置
- [B 站配置指南](./BILIBILI_SETUP.md) - B 站 Cookie 配置

## 🐛 故障排除

### 收不到消息

1. 检查 Bot Token 是否正确
2. 检查 Chat ID 是否正确
3. 确认已给 Bot 发送过消息（点击 Start）
4. 检查网络连接
5. 查看日志：`log/app.log`

### 消息格式异常

1. 检查 Markdown 语法是否正确
2. 查看是否有特殊字符需要转义
3. 检查消息长度是否超限

### 依赖安装失败

```bash
# 使用 uv
uv add python-telegram-bot

# 或使用 pip
pip install python-telegram-bot

# 如果网络问题，使用国内镜像
pip install python-telegram-bot -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 🎉 总结

✅ 项目已成功迁移到 Telegram  
✅ 配置更简单，使用更方便  
✅ 完全向后兼容，无需担心数据丢失  
✅ 详细的文档和故障排除指南  

如有任何问题，请查看文档或提交 Issue。
