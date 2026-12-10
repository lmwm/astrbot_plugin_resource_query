# 流式消息工具
#
# 把异步文本生产者接到 AstrBot 的 STREAMING_RESULT：平台支持原生流式时更新同一条
# 消息；不支持时收集全部文本，最后只发一条普通消息，避免连续多条消息。

from __future__ import annotations

import asyncio
import logging
import random
import time
from collections.abc import AsyncGenerator, Awaitable, Callable

from astrbot.api.event import MessageChain, MessageEventResult, ResultContentType

logger = logging.getLogger(__name__)


class StreamWriter:
    # 生产者写入文本，drain() 按写入顺序产出消息链
    def __init__(self) -> None:
        self._queue: asyncio.Queue[str | None] = asyncio.Queue()
        self._closed = False
        self._last_text = ""

    async def write(self, text: str) -> None:
        # 空分片与连续重复分片不写入，避免流式消息出现重复行
        if not text or self._closed or text == self._last_text:
            return
        self._last_text = text
        await self._queue.put(text)

    async def progress(self, text: str) -> None:
        # 不支持 replace 的平台：进度行追加显示
        await self.write(text)

    async def close(self) -> None:
        if not self._closed:
            self._closed = True
            await self._queue.put(None)

    async def drain(self) -> AsyncGenerator[MessageChain, None]:
        while True:
            text = await self._queue.get()
            if text is None:
                break
            yield MessageChain().message(text)


async def run_producer(
    producer: Callable[[StreamWriter], Awaitable[None]]
) -> AsyncGenerator[MessageChain, None]:
    # 运行文本生产者；生产结束或异常时关闭队列，异常文本作为最后一段发出
    writer = StreamWriter()

    async def runner() -> None:
        try:
            await producer(writer)
        except Exception as e:  # noqa: BLE001
            await writer.write(f"\n出错：{type(e).__name__}: {e}\n")
        finally:
            await writer.close()

    task = asyncio.create_task(runner())
    try:
        async for chain in writer.drain():
            yield chain
    finally:
        if not task.done():
            task.cancel()
        await asyncio.gather(task, return_exceptions=True)


def streaming_result(stream: AsyncGenerator[MessageChain, None]) -> MessageEventResult:
    # 构造一条流式回复结果，由平台适配器负责实际发送
    return (
        MessageEventResult()
        .set_result_content_type(ResultContentType.STREAMING_RESULT)
        .set_async_stream(stream)
    )


async def deliver_text_stream(
    event,
    producer: Callable[[StreamWriter], Awaitable[None]],
) -> MessageEventResult:
    # QQ 官方私聊支持 /stream_messages 的 replace 模式，直接更新同一条消息；
    # 其余平台继续走 AstrBot 的流式结果（不支持流式时收集为一条普通消息）。
    if _is_qq_c2c(event):
        writer = QQStreamWriter(event)
        try:
            await producer(writer)
        except Exception as e:  # noqa: BLE001
            await writer.write(f"\n出错：{type(e).__name__}: {e}\n")
        finally:
            await writer.close()
        return MessageEventResult()

    if event.platform_meta.support_streaming_message:
        return streaming_result(run_producer(producer))

    parts: list[str] = []
    async for chain in run_producer(producer):
        parts.append(chain.get_plain_text())
    return event.plain_result("".join(parts))


def _is_qq_c2c(event) -> bool:
    # 只在 QQ 官方私聊事件上启用 replace 模式
    try:
        import botpy

        return isinstance(event.message_obj.raw_message, botpy.message.C2CMessage)
    except (ImportError, AttributeError):
        return False


class QQStreamWriter:
    # QQ 官方 C2C /stream_messages replace 模式发送器
    def __init__(self, event) -> None:
        source = event.message_obj.raw_message
        self._event = event
        self._openid = str(source.author.user_openid)
        self._msg_id = str(event.message_obj.message_id)
        self._msg_seq = random.randint(1, 100000)
        self._stream_id = ""
        self._index = 0
        self._text = ""
        self._closed = False
        self._sent = False
        self._failed = False
        self._last_sent = 0.0
        self._progress_prefix: str | None = None

    async def write(self, text: str) -> None:
        if not text or self._closed:
            return
        self._text += text
        # 控制普通更新频率；最终状态在 close() 中一定发送
        now = time.monotonic()
        if now - self._last_sent < 0.5:
            return
        await self._send(state=1)

    async def progress(self, text: str) -> None:
        # QQ C2C replace 模式：首次记录进度行之前的前缀，后续只替换进度行
        if not text or self._closed:
            return
        if self._progress_prefix is None:
            self._progress_prefix = self._text
            self._text = self._progress_prefix + text
        else:
            self._text = self._progress_prefix + "\n" + text.lstrip("\n")
        now = time.monotonic()
        if now - self._last_sent < 0.3:
            return
        await self._send(state=1)

    async def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if not self._text:
            return
        if self._failed and not self._sent:
            # 接口不可用时降级为普通单条消息，避免进度完全丢失
            try:
                await self._event.send(MessageChain().message(self._text))
            except Exception as e:  # noqa: BLE001
                logger.warning(f"QQ 流式降级发送失败：{type(e).__name__}: {e}")
            return
        await self._send(state=10, force=True)

    async def _send(self, state: int, force: bool = False) -> None:
        if self._failed and not force:
            return
        try:
            from botpy.http import Route

            payload = {
                "input_mode": "replace",
                "input_state": state,
                "index": self._index,
                "content_type": "markdown",
                "content_raw": self._text,
                "msg_id": self._msg_id,
                "msg_seq": self._msg_seq,
            }
            if self._stream_id:
                payload["stream_msg_id"] = self._stream_id
            route = Route(
                "POST",
                "/v2/users/{user_openid}/stream_messages",
                user_openid=self._openid,
            )
            ret = await self._event.bot.api._http.request(route, json=payload)
            if not isinstance(ret, dict) or not ret.get("id"):
                raise RuntimeError("流式接口未返回消息 ID")
            self._stream_id = self._stream_id or str(ret["id"])
            self._index += 1
            self._sent = True
            self._last_sent = time.monotonic()
        except Exception as e:  # noqa: BLE001
            self._failed = True
            logger.warning(f"QQ C2C 流式发送失败：{type(e).__name__}: {e}")
