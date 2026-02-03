# Telegram 配置快速参考

## 🚀 5分钟快速配置

### 步骤 1: 创建 Bot
1. 打开 Telegram，搜索 `@BotFather`
2. 发送 `/newbot`
3. 输入 Bot 名称（如：`AI视频助手`）
4. 输入用户名（必须以 `bot` 结尾，如：`ai_video_bot`）
5. 复制获得的 Token

### 步骤 2: 获取 Chat ID
1. 搜索 `@userinfobot`
2. 点击 Start 或发送任意消息
3. 复制获得的 ID

### 步骤 3: 配置项目
编辑 `.env` 文件：
```env
TELEGRAM_BOT_TOKEN=你的Token
TELEGRAM_CHAT_ID=你的ChatID
```

### 步骤 4: 安装依赖
```bash
uv add python-telegram-bot
```

### 步骤 5: 测试
```bash
uv run python -c "from services.telegram_bot import TelegramBot; import asyncio; asyncio.run(TelegramBot().send_system_notification('INFO', '测试', '成功！'))"
```

## 📝 配置示例

```env
# 完整配置示例
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789

# 如果是群组
TELEGRAM_CHAT_ID=-1001234567890
```

## 🔗 常用链接

- BotFather: `@BotFather`
- 获取 ID: `@userinfobot` 或 `@get_id_bot`
- API 文档: https://core.telegram.org/bots/api

## ⚠️ 常见错误

| 错误 | 原因 | 解决方法 |
|------|------|----------|
| Unauthorized | Token 错误 | 检查 Token 是否正确 |
| Chat not found | Chat ID 错误 | 检查 ID，确保已给 Bot 发过消息 |
| Connection error | 网络问题 | 检查网络，可能需要代理 |

## 💡 提示

- ✅ Token 格式：`数字:字母数字`
- ✅ 个人 Chat ID：正数
- ✅ 群组 Chat ID：负数（`-100` 开头）
- ⚠️ 必须先给 Bot 发送消息才能收到推送
- ⚠️ 不要分享 Token 给任何人

---

详细文档：[TELEGRAM_SETUP.md](./TELEGRAM_SETUP.md)
