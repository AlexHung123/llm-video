# Telegram 机器人配置指南

本项目已从飞书（Lark）迁移到 Telegram，使用 Telegram Bot 推送视频总结和动态通知。

## 📋 目录

- [为什么选择 Telegram](#为什么选择-telegram)
- [前提条件](#前提条件)
- [快速配置](#快速配置)
- [详细步骤](#详细步骤)
- [常见问题](#常见问题)

## 🎯 为什么选择 Telegram

相比飞书，Telegram 有以下优势：

- ✅ **配置简单** - 无需创建企业应用，只需创建一个 Bot
- ✅ **完全免费** - 无任何使用限制
- ✅ **跨平台** - 支持所有主流平台（iOS、Android、Windows、macOS、Linux、Web）
- ✅ **消息推送** - 实时推送，无需轮询
- ✅ **隐私保护** - 端到端加密，数据安全
- ✅ **易于使用** - 无需复杂的权限配置

## 📝 前提条件

1. 拥有 Telegram 账号
2. 能够访问 Telegram（如果在中国大陆，可能需要使用代理）

## 🚀 快速配置

### 第一步：创建 Telegram Bot

1. **打开 Telegram**，搜索 `@BotFather`（官方机器人管理工具）

2. **发送命令** `/newbot` 创建新机器人

3. **按提示操作**：
   - 输入机器人的**显示名称**（例如：`AI视频助手`）
   - 输入机器人的**用户名**（必须以 `bot` 结尾，例如：`ai_video_helper_bot`）

4. **获取 Bot Token**：
   - 创建成功后，BotFather 会返回一个 Token
   - 格式类似：`1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`
   - **⚠️ 重要：请妥善保管此 Token，不要泄露给他人**

### 第二步：获取 Chat ID

有两种方法获取 Chat ID：

#### 方法一：使用机器人获取（推荐）

1. 在 Telegram 中搜索 `@userinfobot` 或 `@get_id_bot`
2. 点击 **Start** 或发送任意消息
3. 机器人会返回你的 **Chat ID**（一串数字）

#### 方法二：通过 API 获取

1. 先给你创建的 Bot 发送一条消息（任意内容）
2. 在浏览器中访问以下 URL（替换 `YOUR_BOT_TOKEN` 为你的 Token）：
   ```
   https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates
   ```
3. 在返回的 JSON 中找到 `"chat":{"id":123456789}`，这个数字就是你的 Chat ID

#### 如果要发送到群组

1. 将你的 Bot 添加到群组
2. 在群组中发送一条消息（任意内容）
3. 使用方法二的 API 方式获取群组的 Chat ID
4. 群组的 Chat ID 通常是负数（例如：`-1001234567890`）

### 第三步：配置项目

1. **复制环境变量文件**：
   ```bash
   cp env.example .env
   ```

2. **编辑 `.env` 文件**，填入你的配置：
   ```env
   # Telegram 机器人配置
   TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
   TELEGRAM_CHAT_ID=123456789
   ```

3. **安装 Telegram Bot 依赖**：
   ```bash
   uv add python-telegram-bot
   ```

### 第四步：测试配置

运行测试命令：

```bash
uv run python -c "from services.telegram_bot import TelegramBot; import asyncio; asyncio.run(TelegramBot().send_system_notification('INFO', '测试通知', '这是一条测试消息'))"
```

如果配置正确，你应该会在 Telegram 中收到一条测试消息。

## 📖 详细步骤

### 自定义 Bot 设置（可选）

你可以通过 BotFather 自定义你的 Bot：

1. **设置头像**：发送 `/setuserpic` 给 BotFather
2. **设置简介**：发送 `/setdescription` 给 BotFather
3. **设置关于**：发送 `/setabouttext` 给 BotFather
4. **设置命令列表**：发送 `/setcommands` 给 BotFather

### 消息格式说明

本项目发送的消息支持以下格式：

- **粗体文本**：`**文本**`
- *斜体文本*：`*文本*`
- `代码`：`` `代码` ``
- [链接](URL)：`[文本](URL)`

消息会自动转换为 Telegram 的 HTML 格式。

### 高级配置

#### 禁用网页预览

如果你不想在消息中显示链接预览，可以在代码中设置：

```python
await telegram_bot.send_message(
    influencer="博主名",
    platform="平台",
    content="消息内容",
    disable_web_page_preview=True
)
```

#### 发送到多个聊天

如果你想同时发送到多个聊天（例如个人和群组），可以修改 `telegram_bot.py` 中的 `chat_id` 为列表：

```python
# 在 .env 中使用逗号分隔
TELEGRAM_CHAT_ID=123456789,-1001234567890

# 在代码中处理
chat_ids = [int(id.strip()) for id in TELEGRAM_CONFIG["chat_id"].split(",")]
```

## ❓ 常见问题

### Q: 如何找到我的 Bot？

**A**: 在 Telegram 搜索栏中输入你创建的 Bot 用户名（例如：`@ai_video_helper_bot`），点击 **Start** 开始对话。

### Q: Bot Token 泄露了怎么办？

**A**: 立即联系 @BotFather，发送 `/revoke` 命令撤销旧 Token 并生成新的。

### Q: 收不到消息怎么办？

**A**: 检查以下几点：
1. 确认已经给 Bot 发送过至少一条消息（点击 Start）
2. 确认 Chat ID 正确
3. 确认 Bot Token 正确
4. 检查网络连接（如果在中国大陆，可能需要代理）
5. 查看日志文件 `log/app.log` 中的错误信息

### Q: 如何在群组中使用？

**A**: 
1. 将 Bot 添加到群组
2. 给 Bot 管理员权限（可选，但推荐）
3. 在群组中发送一条消息
4. 使用 API 方法获取群组的 Chat ID（负数）
5. 将群组 Chat ID 填入 `.env` 文件

### Q: 消息太长被截断怎么办？

**A**: Telegram 单条消息限制为 4096 个字符。本项目已自动处理长消息分段发送。

### Q: 如何设置消息通知？

**A**: 在 Telegram 中：
- 打开与 Bot 的对话
- 点击右上角的三个点
- 选择 "静音通知" 或 "自定义通知"

### Q: 可以使用现有的 Bot 吗？

**A**: 可以！只要你有 Bot 的 Token，就可以使用。

### Q: 如何删除 Bot？

**A**: 联系 @BotFather，发送 `/deletebot` 命令，然后选择要删除的 Bot。

## 🔒 安全建议

1. **不要分享 Bot Token** - Token 相当于密码，任何人获得 Token 都可以控制你的 Bot
2. **使用环境变量** - 不要将 Token 硬编码在代码中
3. **定期更换 Token** - 如果怀疑 Token 泄露，立即更换
4. **限制 Bot 权限** - 只给 Bot 必要的权限

## 📚 相关资源

- [Telegram Bot API 官方文档](https://core.telegram.org/bots/api)
- [python-telegram-bot 库文档](https://docs.python-telegram-bot.org/)
- [BotFather 使用指南](https://core.telegram.org/bots#6-botfather)

## 🆘 需要帮助？

如果遇到问题：

1. 查看 [常见问题](#常见问题) 部分
2. 检查日志文件 `log/app.log`
3. 在项目 Issues 中搜索类似问题
4. 提交新的 Issue 并附上详细的错误信息

---

**提示**：如果你之前使用飞书，现在迁移到 Telegram，旧的飞书配置可以保留（不会影响 Telegram 功能），但建议删除以避免混淆。
