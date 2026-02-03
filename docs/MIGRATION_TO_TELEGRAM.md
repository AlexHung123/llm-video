# 从飞书迁移到 Telegram 指南

本指南帮助现有用户从飞书（Lark/Feishu）迁移到 Telegram。

## 📋 为什么迁移？

Telegram 相比飞书有以下优势：

- ✅ **配置更简单** - 无需创建企业应用和复杂的卡片模板
- ✅ **完全免费** - 无任何使用限制
- ✅ **更好的跨平台支持** - 支持所有主流平台
- ✅ **更快的推送** - 实时消息推送
- ✅ **更好的隐私保护** - 端到端加密

## 🚀 快速迁移步骤

### 1. 创建 Telegram Bot

详细步骤请参考 [Telegram 配置指南](./TELEGRAM_SETUP.md)

简要步骤：
1. 在 Telegram 中搜索 `@BotFather`
2. 发送 `/newbot` 创建新机器人
3. 获取 Bot Token
4. 获取你的 Chat ID（使用 `@userinfobot`）

### 2. 更新环境变量

编辑 `.env` 文件，添加 Telegram 配置：

```env
# 添加 Telegram 配置
TELEGRAM_BOT_TOKEN=你的Bot Token
TELEGRAM_CHAT_ID=你的Chat ID

# 旧的飞书配置可以保留或删除
# app_id=...
# app_secret=...
# FEISHU_TEMPLATE_ID=...
# FEISHU_TEMPLATE_VERSION=...
# FEISHU_USER_OPEN_ID=...
```

### 3. 安装 Telegram 依赖

```bash
uv add python-telegram-bot
```

或者如果使用 pip：

```bash
pip install python-telegram-bot
```

### 4. 更新代码（如果有自定义）

项目已经自动支持 Telegram，无需修改代码。如果你有自定义代码：

**旧代码（飞书）：**
```python
from services import FeishuBot

bot = FeishuBot()
await bot.send_card_message("博主名", "平台", "内容")
```

**新代码（Telegram）：**
```python
from services import TelegramBot

bot = TelegramBot()
await bot.send_card_message("博主名", "平台", "内容")
```

### 5. 测试配置

运行测试命令：

```bash
uv run python -c "from services.telegram_bot import TelegramBot; import asyncio; asyncio.run(TelegramBot().send_system_notification('INFO', '迁移测试', '如果你收到这条消息，说明迁移成功！'))"
```

### 6. 重启服务

如果你使用 Windows 服务：

```bash
# 停止服务
net stop AIVideoRobot

# 启动服务
net start AIVideoRobot
```

如果你使用其他方式运行：

```bash
# 停止当前运行的程序（Ctrl+C）
# 然后重新启动
uv run python main.py --mode service
```

## 📊 功能对比

| 功能 | 飞书 | Telegram |
|------|------|----------|
| 配置难度 | 复杂（需要创建应用、卡片模板） | 简单（只需 Bot Token 和 Chat ID） |
| 消息格式 | 卡片模板 | Markdown/HTML |
| 图片支持 | 需要上传到飞书 | 直接支持 URL |
| 消息长度 | 较长 | 4096 字符（自动分段） |
| 推送速度 | 快 | 非常快 |
| 跨平台 | 好 | 优秀 |
| 费用 | 免费（企业版有限制） | 完全免费 |

## 🔄 向后兼容性

项目代码已经更新为同时支持飞书和 Telegram：

- 如果配置了 `TELEGRAM_BOT_TOKEN`，将优先使用 Telegram
- 如果只配置了飞书，仍然可以正常工作
- 可以同时配置两者，但只会使用 Telegram

## ⚠️ 注意事项

### 消息格式差异

Telegram 使用 HTML 格式，与飞书的卡片模板不同：

**飞书卡片：**
- 有标题栏和分隔线
- 支持复杂的布局
- 图片需要上传

**Telegram 消息：**
- 纯文本 + HTML 格式
- 更简洁直观
- 图片直接使用 URL

### 图片处理

- **飞书**：需要先上传图片到飞书，获取 image_key
- **Telegram**：直接在消息中使用图片 URL（更简单）

### 消息长度

Telegram 单条消息限制为 4096 字符，超长消息会自动分段发送。

## 🐛 常见问题

### Q: 迁移后还能用飞书吗？

A: 可以，但不推荐。如果你同时配置了 Telegram 和飞书，系统会优先使用 Telegram。

### Q: 如何完全移除飞书？

A: 
1. 从 `.env` 文件中删除所有飞书相关配置
2. 可选：删除 `services/feishu.py` 文件（不影响运行）
3. 可选：卸载飞书 SDK：`uv remove lark-oapi`

### Q: 迁移后历史数据会丢失吗？

A: 不会。监控状态（`data/bilibili_state.json`）不受影响，迁移后会继续从上次的位置监控。

### Q: 消息格式看起来不一样？

A: 是的，Telegram 的消息格式更简洁。如果你想自定义格式，可以修改 `services/telegram_bot.py` 中的 `_convert_markdown_to_html` 方法。

### Q: 可以发送到多个 Telegram 聊天吗？

A: 可以，但需要修改代码。参考 [Telegram 配置指南](./TELEGRAM_SETUP.md) 中的"高级配置"部分。

## 📝 回滚到飞书

如果你想回滚到飞书：

1. 在 `.env` 中注释掉 Telegram 配置：
   ```env
   # TELEGRAM_BOT_TOKEN=...
   # TELEGRAM_CHAT_ID=...
   ```

2. 确保飞书配置正确：
   ```env
   app_id=你的飞书应用ID
   app_secret=你的飞书应用密钥
   FEISHU_TEMPLATE_ID=你的模板ID
   FEISHU_TEMPLATE_VERSION=你的模板版本
   FEISHU_USER_OPEN_ID=你的用户ID
   ```

3. 重启服务

## 🎉 迁移完成

恭喜！你已经成功迁移到 Telegram。现在你可以：

- 在 Telegram 中接收视频总结和动态通知
- 享受更简单的配置和更快的推送
- 使用 Telegram 的所有便利功能

如有任何问题，请查看 [Telegram 配置指南](./TELEGRAM_SETUP.md) 或提交 Issue。
