# -*- coding: utf-8 -*-
"""
Telegram 机器人服务模块

提供 Telegram 消息发送功能，替代原有的飞书服务
"""

import asyncio
import logging
import re
from typing import Optional, Callable, Any
from datetime import datetime

try:
    from telegram import Bot
    from telegram.constants import ParseMode
    from telegram.error import TelegramError, TimedOut
    from telegram.request import HTTPXRequest
    TELEGRAM_SDK_AVAILABLE = True
except ImportError:
    TELEGRAM_SDK_AVAILABLE = False
    Bot = None
    ParseMode = None
    TelegramError = Exception
    TimedOut = Exception
    HTTPXRequest = None

from config import TELEGRAM_CONFIG


class TelegramBot:
    """
    Telegram 机器人客户端
    
    用于发送视频总结和系统通知到 Telegram
    """
    
    # 通知级别常量
    LEVEL_INFO = "INFO"
    LEVEL_WARNING = "WARNING"
    LEVEL_ERROR = "ERROR"
    
    # 级别对应的emoji
    LEVEL_EMOJI = {
        "INFO": "✅",
        "WARNING": "⚠️",
        "ERROR": "❌",
    }
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
        # Telegram 配置
        self.bot_token = TELEGRAM_CONFIG["bot_token"]
        self.chat_id = TELEGRAM_CONFIG["chat_id"]
        
        # 检查配置状态
        self.has_config = bool(
            self.bot_token and self.chat_id and TELEGRAM_SDK_AVAILABLE
        )
        
        if not self.has_config:
            self.logger.warning(
                "Telegram 配置不完整或 python-telegram-bot 未安装，消息将仅在日志中显示"
            )
        else:
            # 初始化 Telegram Bot，配置超时
            request = HTTPXRequest(
                connection_pool_size=8,
                read_timeout=30.0,
                write_timeout=30.0,
                connect_timeout=30.0,
                pool_timeout=30.0
            )
            self.bot = Bot(token=self.bot_token, request=request)
            self.logger.info("Telegram 机器人已配置")
    
    def _format_markdown_for_telegram(self, markdown_content: str) -> str:
        """
        将 Markdown 内容格式化为 Telegram MarkdownV2 格式
        
        Args:
            markdown_content: 原始 Markdown 内容
            
        Returns:
            str: 格式化后的内容
        """
        # Telegram MarkdownV2 需要转义的特殊字符
        # 但我们使用 HTML 模式会更简单
        return markdown_content
    
    def _convert_markdown_to_html(self, markdown_content: str) -> str:
        """
        将简单的 Markdown 转换为 HTML（用于 Telegram）
        
        Args:
            markdown_content: Markdown 格式内容
            
        Returns:
            str: HTML 格式内容
        """
        html = markdown_content
        
        # 转换标题
        html = re.sub(r'^### (.+)$', r'<b>\1</b>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.+)$', r'<b>\1</b>', html, flags=re.MULTILINE)
        html = re.sub(r'^# (.+)$', r'<b>\1</b>', html, flags=re.MULTILINE)
        
        # 转换粗体
        html = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html)
        
        # 转换斜体
        html = re.sub(r'\*(.+?)\*', r'<i>\1</i>', html)
        
        # 转换链接
        html = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', html)
        
        # 转换代码块
        html = re.sub(r'```(.+?)```', r'<pre>\1</pre>', html, flags=re.DOTALL)
        html = re.sub(r'`(.+?)`', r'<code>\1</code>', html)
        
        return html
    
    async def _send_with_retry(self, func: Callable, *args, **kwargs) -> Any:
        """
        带重试机制的发送函数
        
        Args:
            func: 要执行的异步函数
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            执行结果
        
        Raises:
            TelegramError: 最后一次重试失败后抛出
        """
        max_retries = 3
        last_error = None
        
        for attempt in range(max_retries):
            try:
                return await func(*args, **kwargs)
            except TimedOut as e:
                last_error = e
                wait_time = (attempt + 1) * 2
                self.logger.warning(f"Telegram 请求超时，正在重试 ({attempt + 1}/{max_retries})... 等待 {wait_time}秒")
                await asyncio.sleep(wait_time)
            except Exception as e:
                # 其他错误直接抛出
                raise e
        
        # 如果重试次数用完，抛出最后一个超时错误
        if last_error:
            raise last_error

    async def send_message(
        self, 
        influencer: str, 
        platform: str, 
        markdown_content: str,
        disable_web_page_preview: bool = False
    ) -> bool:
        """
        发送消息到 Telegram
        
        Args:
            influencer: 博主名称
            platform: 平台名称
            markdown_content: Markdown 格式的内容
            disable_web_page_preview: 是否禁用网页预览
            
        Returns:
            bool: 发送成功返回 True
        """
        if not self.has_config:
            # 回退到日志模式
            self.logger.info(
                f"[Mock Telegram 消息] [{platform}] {influencer}\n{markdown_content}"
            )
            return True
        
        try:
            # 构建消息标题
            header = f"🎬 <b>{platform}</b>\n"
            header += f"👤 <b>{influencer}</b>\n"
            header += f"{'─' * 30}\n\n"
            
            # 转换 Markdown 为 HTML
            html_content = self._convert_markdown_to_html(markdown_content)
            
            # 组合完整消息
            full_message = header + html_content
            
            # 如果消息太长，需要分段发送（Telegram 限制 4096 字符）
            max_length = 4096
            if len(full_message) > max_length:
                self.logger.warning(f"消息过长 ({len(full_message)} 字符)，将分段发送")
                
                # 发送标题
                await self._send_with_retry(
                    self.bot.send_message,
                    chat_id=self.chat_id,
                    text=header,
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=disable_web_page_preview
                )
                
                # 分段发送内容
                chunks = []
                current_chunk = ""
                for line in html_content.split('\n'):
                    if len(current_chunk) + len(line) + 1 > max_length - 100:
                        chunks.append(current_chunk)
                        current_chunk = line
                    else:
                        current_chunk += line + '\n'
                if current_chunk:
                    chunks.append(current_chunk)
                
                for chunk in chunks:
                    await self._send_with_retry(
                        self.bot.send_message,
                        chat_id=self.chat_id,
                        text=chunk,
                        parse_mode=ParseMode.HTML,
                        disable_web_page_preview=disable_web_page_preview
                    )
                    await asyncio.sleep(0.5)  # 避免发送太快
            else:
                # 直接发送
                await self._send_with_retry(
                    self.bot.send_message,
                    chat_id=self.chat_id,
                    text=full_message,
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=disable_web_page_preview
                )
            
            self.logger.info(f"Telegram 消息发送成功: {influencer} - {platform}")
            return True
            
        except TelegramError as e:
            self.logger.error(f"Telegram 消息发送失败: {e}")
            return False
        except Exception as e:
            self.logger.error(f"发送 Telegram 消息异常: {e}")
            # 回退到日志模式
            self.logger.info(
                f"[Mock Telegram 消息] [{platform}] {influencer}\n{markdown_content}"
            )
            return False
    
    async def send_card_message(
        self, 
        influencer: str, 
        platform: str, 
        markdown_content: str
    ) -> bool:
        """
        发送卡片消息（兼容原 Feishu 接口）
        
        Args:
            influencer: 博主名称
            platform: 平台名称
            markdown_content: Markdown 格式的内容
            
        Returns:
            bool: 发送成功返回 True
        """
        return await self.send_message(influencer, platform, markdown_content)
    
    async def send_system_notification(
        self, 
        level: str, 
        title: str, 
        content: str
    ) -> bool:
        """
        发送系统状态通知
        
        Args:
            level: 通知级别 (INFO/WARNING/ERROR)
            title: 通知标题
            content: 通知内容（支持 Markdown）
            
        Returns:
            bool: 发送成功返回 True
        """
        try:
            # 获取级别对应的 emoji
            emoji = self.LEVEL_EMOJI.get(level, "📢")
            
            # 格式化通知内容
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            formatted_content = f"{emoji} <b>{level}</b>\n\n"
            formatted_content += f"<b>{title}</b>\n\n"
            
            # 转换内容为 HTML
            html_content = self._convert_markdown_to_html(content)
            formatted_content += f"{html_content}\n\n"
            formatted_content += f"{'─' * 30}\n"
            formatted_content += f"⏰ {timestamp}"
            
            if not self.has_config:
                self.logger.info(f"[系统通知] [{level}] {title}: {content}")
                return True
            
            # 发送消息
            await self._send_with_retry(
                self.bot.send_message,
                chat_id=self.chat_id,
                text=formatted_content,
                parse_mode=ParseMode.HTML
            )
            
            self.logger.info(f"系统通知发送成功: {title}")
            return True
            
        except Exception as e:
            self.logger.error(f"发送系统通知异常: {e}")
            # 即使发送失败也在日志中记录
            self.logger.info(f"[系统通知] [{level}] {title}: {content}")
            return False


async def _demo():
    """演示函数"""
    logging.basicConfig(level=logging.INFO)
    bot = TelegramBot()
    
    # 测试消息
    test_content = """
# 📌 核心观点
- 这是测试要点 1
- 这是测试要点 2

## 💡 关键亮点
这是一个**测试消息**，包含*斜体*和`代码`。

[查看原视频](https://example.com)
"""
    
    await bot.send_card_message("测试博主", "哔哩哔哩", test_content)
    await bot.send_system_notification("INFO", "测试通知", "这是一个测试系统通知")


if __name__ == "__main__":
    asyncio.run(_demo())
