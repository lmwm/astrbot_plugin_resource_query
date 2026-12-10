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
    # QQ 官方私聊使用“完整快照”流：AstrBot 的 QQ 适配器按整条消息内容更新，
    # 这样进度行可以在原消息内替换；其它平台继续走原有流式结果/单条降级。
    if _is_qq_c2c(event):
        return streaming_result(run_snapshot_producer(producer))

    if event.platform_meta.support_streaming_message:
        return streaming_result(run_producer(producer))

    parts: list[str] = []
    async for chain in run_producer(producer):
        parts.append(chain.get_plain_text())
    return event.plain_result("".join(parts))


def _is_qq_c2c(event) -> bool:
    # 只在 QQ 官方私聊事件上启用完整快照流
    try:
        import botpy

        return isinstance(event.message_obj.raw_message, botpy.message.C2CMessage)
    except (ImportError, AttributeError):
        return False


class SnapshotWriter:
    # 收集完整正文；每次变更发布一个完整快照，由 AstrBot 的 QQ 流式适配器
    # 按整条消息内容更新。
    def __init__(self) -> None:
        self._queue: asyncio.Queue[str | None] = asyncio.Queue(maxsize=1)
        self._text = ""
        self._closed = False
        self._progress_prefix: str | None = None

    async def write(self, text: str) -> None:
        if not text or self._closed:
            return
        self._text += text
        await self._publish()

    async def progress(self, text: str) -> None:
        # 首次记录进度行前的正文，后续只替换进度行
        if not text or self._closed:
            return
        if self._progress_prefix is None:
            self._progress_prefix = self._text
            self._text = self._progress_prefix + text
        else:
            self._text = self._progress_prefix + "\n" + text.lstrip("\n")
        await self._publish()

    async def _publish(self) -> None:
        # 只保留最新快照，避免生产者快于平台发送时堆积旧进度
        while self._queue.full():
            try:
                self._queue.get_nowait()
            except asyncio.QueueEmpty:
                break
        await self._queue.put(self._text)

    async def close(self) -> None:
        if self._closed:
            return
        if self._text:
            await self._publish()
        self._closed = True
        await self._queue.put(None)

    async def drain(self) -> AsyncGenerator[str, None]:
        while True:
            text = await self._queue.get()
            if text is None:
                break
            yield text


async def run_snapshot_producer(
    producer: Callable[[object], Awaitable[None]]
) -> AsyncGenerator[MessageChain, None]:
    # 运行生产者，每次输出完整快照；快照间隔大于 AstrBot 的流式节流周期，
    # 避免上一帧尚未发出就被下一帧覆盖。
    writer = SnapshotWriter()

    async def runner() -> None:
        try:
            await producer(writer)
        except Exception as e:  # noqa: BLE001
            await writer.write(f"\n出错：{type(e).__name__}: {e}\n")
        finally:
            await writer.close()

    task = asyncio.create_task(runner())
    try:
        async for text in writer.drain():
            yield MessageChain().message(text)
            await asyncio.sleep(1.05)
    finally:
        if not task.done():
            task.cancel()
        await asyncio.gather(task, return_exceptions=True)
