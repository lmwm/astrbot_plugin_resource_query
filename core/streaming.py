# 流式消息工具
#
# 把异步文本生产者接到 AstrBot 的 STREAMING_RESULT：平台支持原生流式时更新同一条
# 消息；不支持时收集全部文本，最后只发一条普通消息，避免连续多条消息。

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator, Awaitable, Callable

from astrbot.api.event import MessageChain, MessageEventResult, ResultContentType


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
        # 进度行按平台流式协议追加显示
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
    # 平台支持原生流式时更新同一条消息；不支持时收集全部文本，最后只发一条普通消息。
    # QQ 官方私聊的流式协议只保证追加，不保证替换已发送前缀，因此进度行按追加显示。
    if event.platform_meta.support_streaming_message:
        return streaming_result(run_producer(producer))

    parts: list[str] = []
    async for chain in run_producer(producer):
        parts.append(chain.get_plain_text())
    return event.plain_result("".join(parts))
