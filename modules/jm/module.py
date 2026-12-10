# JMComic 漫画下载模块
#
# 只负责指令语义与消息编排：解析参数、查询、下载，并把整个流程拼成一条流式消息。
# 目录、缓存、下载由 JMService 负责；服务只产出数据，不拼用户文案。
#
# 流程：收到指令 → 查询信息 → 发送信息 → 已下载则跳过 → 下载 → 完成。
#
# 限制：仅允许私聊使用。

from __future__ import annotations

import asyncio
import shutil
import time
from pathlib import Path
from typing import ClassVar

from astrbot.core.utils.astrbot_path import get_astrbot_data_path

from ...common.module_log import log_separator, module_logger
from ...common.utils import parse_int
from ...core import dependencies
from ...core.module import ModuleBase
from ...core.streaming import deliver_text_stream
from .config import (
    CONFIG_FIELDS,
    CONFIG_GROUPS,
    DEFAULT_DOWNLOAD_DIR_TEMPLATE,
    OPTION_FIELDS,
    PLUGIN_NAME_TOKEN,
)
from .models import AlbumInfo, DownloadProgress, JMError
from .service import JMService
from .utils import normalize_album_id, pick_display_name

logger = module_logger("jm")

# 指令提示：属于用法说明，不随模板变化
_PRIVATE_ONLY_TEXT = "JM 下载仅支持私聊使用，请私聊发送指令"
_USAGE_SHORT = "用法：/jm [-F] [-y] <漫画ID[/漫画ID…]>；/jm LS；/jm -c [漫画ID[/漫画ID…]]；/jm help"
_USAGE_TEXT = (
    f"{_USAGE_SHORT}\n"
    "例如：/jm 123456、/jm 123456/789012、/jm -F 123456、/jm -y 123456、/jm LS、/jm -c 123456\n"
    "多个 ID 用 / 分隔，或直接用空格分隔；会各自建立下载任务并按并发上限排队\n"
    "-F（不区分大小写）表示忽略已下载内容，全部重新下载\n"
    "-y（或 yes，不区分大小写）确认下载超过 10 章的漫画\n"
    "-c（或 cancel/stop）清除指定任务；不带 ID 时清除全部，当前图片完成后停止\n"
    "LS（不区分大小写）列出当前下载任务与进度\n"
    "help（或 -h）显示本帮助"
)
_INVALID_ID_TEXT = f"无效的漫画 ID\n{_USAGE_SHORT}"

# 章节数超过该值时先要求二次确认
_CONFIRM_CHAPTER_THRESHOLD = 10

# 已删除的配置项；旧 config.json 里可能还留着，加载时清掉
_REMOVED_CONFIG_KEYS = (
    "jm_download_dir",
    "jm_dir_rule",
    "jm_make_pdf",
    "jm_send_file",
    "jm_max_file_size",
    "jm_jpeg_quality",
    "jm_show_info",
    "jm_info_after_download",
    "message_progress",
    "message_progress_count",
    "message_start",
    "message_cached",
    "message_downloaded",
    "message_done",
    "message_too_large",
    "message_send_failed",
    "message_no_pdf",
    "message_info",
    "message_confirm",
    "message_cancelled",
    "message_received",
    "message_error",
    "message_missing_deps",
)


class _ProgressReporter:
    # 把下载进度按章节与 25% 阈值节流后写入流，避免逐页刷屏

    def __init__(self, writer) -> None:
        self._writer = writer
        self._chapter = 0
        self._step = -1
        self._pages = -1

    @staticmethod
    def _bar(percent: int, width: int = 10) -> str:
        # 用 Unicode 方块显示 10 格进度条，避免额外依赖
        filled = max(0, min(width, percent * width // 100))
        return "█" * filled + "░" * (width - filled)

    async def report(self, progress: DownloadProgress) -> None:
        chapter = progress.chapter_index or 1
        chapters = max(progress.chapters_total or 1, chapter)
        total = progress.chapter_pages_total
        if total > 0:
            done = min(progress.chapter_pages_done, total)
            percent = done * 100 // total
            step = min(100, percent // 25 * 25)
            if chapter == self._chapter and step <= self._step:
                return
            first_line = self._chapter == 0
            self._chapter = chapter
            self._step = step
            prefix = "\n" if first_line else ""
            await self._writer.write(
                f"{prefix}下载中：第 {chapter:03d}/{chapters:03d} 章 · "
                f"页 {done:03d}/{total:03d}（{percent:03d}%） "
                f"{self._bar(percent)}\n"
            )
            return

        done = progress.chapter_pages_done
        if chapter == self._chapter and done <= self._pages:
            return
        first_line = self._chapter == 0
        self._chapter = chapter
        self._pages = done
        prefix = "\n" if first_line else ""
        await self._writer.write(
            f"{prefix}下载中：第 {chapter:03d}/{chapters:03d} 章 · 已下载 {done} 页\n"
        )


class JMModule(ModuleBase):
    # JMComic 漫画下载模块

    #  默认配置（来自 config.py）

    config_fields = CONFIG_FIELDS
    config_groups = CONFIG_GROUPS

    #  运行依赖（插件初始化时统一检查与补装）
    required_packages: ClassVar[dict[str, str]] = {
        "jmcomic": "jmcomic",
        "PIL": "Pillow",
        "zhconv": "zhconv",
    }

    def __init__(self, plugin_dir, plugin_name: str) -> None:
        super().__init__(plugin_dir, plugin_name)
        self._data_root = Path(get_astrbot_data_path()).resolve()
        download_dir_text = self._download_dir_text()
        self._service = JMService(
            download_dir=(self._data_root / download_dir_text).resolve(),
            download_dir_text=download_dir_text,
            legacy_dir=self._data_root / "JMDownload",
            option_file=self.get_config_path() / "option.yaml",
        )
        self._semaphore: asyncio.Semaphore | None = None
        self._semaphore_limit = 0
        # 正在进行的下载任务；供 /jm LS 查询，任务结束后移除
        self._tasks: list[dict] = []

    #  元信息

    @property
    def module_name(self) -> str:
        return "jm"

    @property
    def module_title(self) -> str:
        return "JM 下载"

    @property
    def module_icon(self) -> str:
        return "⇩"

    @property
    def module_desc(self) -> str:
        return "JMComic 漫画下载（仅私聊）"

    #  模块配置

    def load_module_config(self) -> dict:
        # 普通字段来自 config.json；下载参数从 option.yaml 读入并覆盖同名表单字段
        config = super().load_module_config()
        config.update(self._service.read_option_values())

        # 旧文件里可能残留可配置的规则/路径，统一纠正为固定值
        if self._service.option_file.is_file():
            self._service.enforce_fixed_dir()

        self._service.bind_config(config)
        return config

    def _download_dir_text(self) -> str:
        # 下载根文案（相对数据根）：在这里展开插件名，禁止把 {plugin} 原样落盘
        return DEFAULT_DOWNLOAD_DIR_TEMPLATE.replace(
            PLUGIN_NAME_TOKEN, self._plugin_name
        )

    def save_module_config(self, config: dict) -> bool:
        # 下载参数字段写 option.yaml，config.json 只存其余字段
        option_values = {
            key: config[key] for key in OPTION_FIELDS if key in config
        }

        plain = {
            key: value for key, value in config.items() if key not in OPTION_FIELDS
        }

        saved = super().save_module_config(plain)
        if saved:
            self._service.update_option_values(option_values)
            self._service.bind_config(self.load_module_config())
        return saved

    async def api_reset_config(self):
        # 恢复默认：带 group 时只重置当前配置页；不带时兼容旧行为，全部重置
        from astrbot.api.web import json_response, request

        payload = await request.json(default={})
        group = ""
        if isinstance(payload, dict):
            group = str(payload.get("group") or "").strip()

        if group == "option":
            # 「模块设置」页：option 表单字段写回 option.yaml 默认值，其余字段从 config.json 删除
            defaults = self._config_store.default_values()
            self._config_store.remove_values(self._group_field_keys("option"))
            self._service.update_option_values(
                {key: defaults[key] for key in OPTION_FIELDS}
            )
            config = self.load_module_config()
            return json_response(
                {"status": "ok", "config": self.config_payload(config)}
            )

        if group:
            keys = self._group_field_keys(group)
            if keys:
                self._config_store.remove_values(keys)
            config = self.load_module_config()
            return json_response(
                {"status": "ok", "config": self.config_payload(config)}
            )

        self._config_store.reset()
        self._service.reset_option_file()
        config = self.load_module_config()
        return json_response(
            {"status": "ok", "config": self.config_payload(config)}
        )

    #  生命周期

    async def on_load(self) -> None:
        # 插件初始化已统一补装过；这里再复查一次，缺库只记日志，不阻断加载
        await super().on_load()
        self._migrate_option_location()
        self._cleanup_placeholder_dir()
        self._service.ensure_option_file()
        self._migrate_download_params()
        self._service.bind_config(self.load_module_config())
        missing = dependencies.missing(self.required_packages)
        if missing:
            logger.error(
                f"缺少运行依赖：{'、'.join(missing)}；"
                f"未安装的模块：{'、'.join(dependencies.missing_modules(self.required_packages))}，"
                "/jm 只提示安装，不会下载"
            )

    def _migrate_option_location(self) -> None:
        # 6.16.x 的 option 在插件数据根；6.17.0 起与 config.json 同目录
        # 6.40 起扩展名改为 .yaml：旧 .yml 自动改名
        new = self._service.option_file
        candidates = (
            self.get_data_path() / "option.yaml",
            self.get_data_path() / "option.yml",
            self.get_config_path() / "option.yml",
        )
        for old in candidates:
            if old == new or not old.is_file():
                continue

            try:
                if not new.is_file():
                    new.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(old), str(new))
                    logger.info(
                        f"已将 {old.name} 迁移到 {new.parent.name}/option.yaml"
                    )
                    continue
                # 新文件已存在：保留旧文件并提示，避免覆盖用户配置
                logger.warning(f"旧配置文件 {old} 仍存在，请手动确认后删除")
            except OSError as e:
                logger.warning(f"迁移 {old.name} 失败：{type(e).__name__}: {e}")

    def _cleanup_placeholder_dir(self) -> None:
        # 6.27.0 及更早版本构造服务时没展开 {plugin}，会在 plugin_data 下留
        # 字面量 {plugin}/JMDownload 空目录；只删空目录，有内容时保留并提示
        stray = self._data_root / "plugin_data" / PLUGIN_NAME_TOKEN
        if not stray.is_dir():
            return

        try:
            entries = list(stray.iterdir())
            if any(not entry.is_dir() or any(entry.iterdir()) for entry in entries):
                logger.warning(f"残留目录 {stray} 内有文件，未自动删除，请手动确认")
                return
            for entry in entries:
                entry.rmdir()
            stray.rmdir()
        except OSError as e:
            logger.warning(f"清理残留目录失败：{stray}：{type(e).__name__}: {e}")
            return

        logger.info("已清理旧版本残留的空目录：plugin_data/{plugin}")

    def _migrate_download_params(self) -> None:
        # 旧版把下载参数存在 config.json；搬到 option.yaml 后删除旧键
        user_values = self._config_store.user_values()
        legacy = {
            key: value for key, value in user_values.items() if key in OPTION_FIELDS
        }
        if legacy:
            self._service.update_option_values(legacy)
            self._config_store.remove_values(list(legacy))
            logger.info(f"已将 {len(legacy)} 个下载参数迁移到 option.yaml")

        # 已删除的配置项；旧 config.json 里可能还留着，加载时清掉
        removed = [
            key
            for key in _REMOVED_CONFIG_KEYS
            if key in self._config_store.user_keys()
        ]
        if removed:
            self._config_store.remove_values(removed)
            logger.info(f"已清理过期的 JM 配置项：{'、'.join(removed)}")

    #  指令

    def get_commands(self) -> list[dict]:
        return [
            {
                "name": "jm",
                "desc": "下载 JMComic 漫画：/jm [-F] [-y] <ID[/ID…]>；/jm LS；/jm -c [ID]；/jm help",
            }
        ]

    async def handle_command(self, command: str, args: list[str], event):
        if command != "jm":
            return

        if event.get_group_id():
            yield event.plain_result(_PRIVATE_ONLY_TEXT)
            return

        if not args:
            yield event.plain_result(_USAGE_TEXT)
            return

        if args[0].lower() in ("help", "-h", "--help"):
            yield event.plain_result(_USAGE_TEXT)
            return

        if args[0].lower() == "ls":
            yield event.plain_result(self._format_tasks())
            return

        if args[0].lower() in ("-c", "cancel", "stop"):
            yield event.plain_result(self._cancel_tasks(args[1:]))
            return

        album_texts, force, confirmed = self._split_options(args)
        album_ids, invalid = self._parse_album_ids(album_texts)
        if invalid:
            yield event.plain_result(
                f"无效的漫画 ID：{'、'.join(invalid)}\n{_USAGE_SHORT}"
            )
            return
        if not album_ids:
            yield event.plain_result(_USAGE_TEXT)
            return

        # 依赖由插件初始化时统一检查与补装；这里只复查，仍缺就提示，不抛 ModuleNotFoundError
        missing = dependencies.missing(self.required_packages)
        if missing:
            logger.error(
                f"拒绝下载：缺少运行依赖 "
                f"{'、'.join(missing)}"
                f"（模块 {'、'.join(dependencies.missing_modules(self.required_packages))}）"
            )
            yield event.plain_result(f"缺少运行依赖：{'、'.join(missing)}")
            return

        await self._service.ensure_ready()

        async def produce(writer):
            await self._stream_downloads(album_ids, force, confirmed, writer)

        yield await deliver_text_stream(event, produce)

    @staticmethod
    def _split_options(args: list[str]) -> tuple[list[str], bool, bool]:
        # -F 强制全量重下；-y / yes 确认大章节下载；其余参数是 ID（可多个）
        force = False
        confirmed = False
        album_texts: list[str] = []
        for item in args:
            lowered = item.lower()
            if lowered == "-f":
                force = True
            elif lowered in ("-y", "yes"):
                confirmed = True
            elif lowered == "-c":
                continue
            else:
                album_texts.append(item)
        return album_texts, force, confirmed

    @staticmethod
    def _album_id_texts(args: list[str]) -> list[str]:
        # URL 整体保留；其余按 / 拆分（1200169/125603），空格分隔的多个参数已在调用方收集
        result: list[str] = []
        for item in args:
            if "://" in item or "/album/" in item or "/photo/" in item:
                result.append(item)
            else:
                result.extend(part for part in item.split("/") if part.strip())
        return result

    @classmethod
    def _parse_album_ids(cls, texts: list[str]) -> tuple[list[int], list[str]]:
        album_ids: list[int] = []
        invalid: list[str] = []
        for text in cls._album_id_texts(texts):
            album_id = normalize_album_id(text)
            if album_id is None:
                invalid.append(text)
                continue
            if album_id not in album_ids:
                album_ids.append(album_id)
        return album_ids, invalid

    #  流式流程

    async def _stream_downloads(
        self, album_ids: list[int], force: bool, confirmed: bool, writer
    ) -> None:
        # 单个任务直接执行；多个任务并发写入同一条流，文本按写入顺序追加
        if len(album_ids) == 1:
            await self._stream_download(album_ids[0], force, confirmed, writer)
            return

        tasks = [
            asyncio.create_task(
                self._stream_download(album_id, force, confirmed, writer)
            )
            for album_id in album_ids
        ]
        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for album_id, result in zip(album_ids, results):
                if isinstance(result, BaseException):
                    await writer.write(
                        f"\nJM{album_id} 处理失败：{type(result).__name__}: {result}\n"
                    )
        finally:
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)

    async def _stream_download(
        self, album_id: int, force: bool, confirmed: bool, writer
    ) -> None:
        # 一次下载的完整流程；所有过程文本写入同一条流
        label = "强制重下" if force else "按需下载"
        log_separator(logger, f"JM 下载开始：ID {album_id}（{label}）")

        variables = {"id": str(album_id), "title": "未知"}
        task = {
            "id": album_id,
            "title": "未知",
            "force": force,
            "status": "准备中",
            "progress": None,
            "started": time.monotonic(),
        }
        self._tasks.append(task)

        try:
            await writer.write(f"正在查询 JM{album_id}…\n")
            async for text in self._run_flow_text(
                album_id, force, confirmed, variables, task, writer
            ):
                await writer.write(text)
        except JMError as e:
            logger.error(f"JM{album_id} 流程失败：{e}")
            await writer.write(f"\n失败：{e}\n")
        except Exception as e:  # noqa: BLE001
            error = f"{type(e).__name__}: {e}"
            logger.error(f"JM{album_id} 下载过程异常：{error}")
            await writer.write(f"\n失败：{error}\n")
        finally:
            try:
                self._tasks.remove(task)
            except ValueError:
                pass
            log_separator(logger, f"JM 下载结束：ID {album_id}")

    async def _run_flow_text(
        self,
        album_id: int,
        force: bool,
        confirmed: bool,
        variables: dict,
        task: dict,
        writer,
    ):
        # 1 查询漫画信息：失败直接报错，不进入下载
        try:
            info = await self._service.get_album_info(album_id, force=force)
        except JMError as e:
            task["status"] = "查询失败"
            logger.warning(f"JM{album_id} 查询失败：{e}")
            yield f"\n失败：{e}\n"
            return
        # 章节 ID 会被 jmcomic 重定向到所属本子；后续判定、下载与目录统一用实际本子 ID
        if str(info.id).isdigit() and int(info.id) != album_id:
            album_id = int(info.id)
        task["id"] = album_id
        task["title"] = self._message_title(info)

        # 2 已下载判定：漫画信息里每章行尾显示【√】或【×】
        downloaded = not force and self._service.is_downloaded(
            str(album_id), info.page_count
        )
        task["status"] = "已下载" if downloaded else "待下载"
        variables.update(
            self._info_variables(album_id, info, all_downloaded=downloaded)
        )

        # 3 输出漫画信息；已下载时到此结束
        yield self._format_info(variables) + "\n"
        if downloaded:
            return

        # 4 超过 10 章且未带 -y：先要求确认，不下载
        if not confirmed and info.chapter_count > _CONFIRM_CHAPTER_THRESHOLD:
            task["status"] = "等待确认"
            command = f"/jm -F -y {album_id}" if force else f"/jm -y {album_id}"
            yield f"\n该漫画共 {info.chapter_count} 章，确认下载请回复：{command}\n"
            return

        # 5 下载；进度同时写入任务表与流式消息
        reporter = _ProgressReporter(writer)

        async def record(progress: DownloadProgress) -> None:
            task["progress"] = progress
            if task.get("cancelled"):
                raise RuntimeError("下载已取消")
            await reporter.report(progress)

        page_text = f"{info.page_count:03d}" if info.page_count > 0 else "未知"
        chapter_text = f"{info.chapter_count:03d}"
        yield f"\n开始下载（{chapter_text} 章 / {page_text} 页）…\n"

        config = self._service.config or self.load_module_config()
        task["status"] = "等待下载槽"
        async with self._get_semaphore(config):
            if task.get("cancelled"):
                task["status"] = "已取消"
                yield f"\n已取消下载：JM{album_id}\n"
                return
            task["status"] = "下载中"
            result = await self._service.download(
                album_id,
                progress=record,
                force=force,
                info=info,
            )
        task["status"] = "收尾中"

        # 取消请求优先于库返回的错误；取消晚于完成时按完成处理
        if task.get("cancelled") and not result.success:
            task["status"] = "已取消"
            yield f"\n已取消下载：JM{album_id}\n"
            return

        if not result.success:
            yield f"\n失败：{result.error or '未知错误'}\n"
            return

        # 服务侧会用实际下载数与接口详情修正信息，这里同步任务标题
        if result.album_info is not None:
            variables.update(
                self._info_variables(
                    album_id, result.album_info, all_downloaded=True
                )
            )

        yield f"\n下载完成：JM{album_id}（{result.image_count:03d} 张图片）\n"

    #  任务查询（/jm LS）

    def _cancel_tasks(self, args: list[str]) -> str:
        # 清除指定漫画（不带 ID 则全部）；在新图片回调时中断，避免线程强杀
        if not self._tasks:
            return "当前没有下载任务"

        album_ids, invalid = self._parse_album_ids(args)
        if invalid:
            return f"无效的漫画 ID：{'、'.join(invalid)}\n用法：/jm -c [漫画ID]"

        targets = [
            task
            for task in self._tasks
            if not album_ids or task.get("id") in album_ids
        ]
        if not targets:
            ids = "、".join(f"JM{album_id}" for album_id in album_ids)
            return f"没有正在下载的 {ids}"

        for task in targets:
            task["cancelled"] = True
            task["status"] = "取消中"
        ids = "、".join(f"JM{task.get('id')}" for task in targets)
        return f"已请求清除：{ids}\n当前图片完成后停止"

    def _format_tasks(self) -> str:
        if not self._tasks:
            return "当前没有下载任务"
        lines = [f"当前下载任务（{len(self._tasks)}）："]
        now = time.monotonic()
        for index, task in enumerate(self._tasks, start=1):
            title = str(task.get("title") or "未知")
            force = "（强制重下）" if task.get("force") else ""
            progress = task.get("progress")
            if progress is None:
                detail = str(task.get("status") or "准备中")
            else:
                detail = self._task_progress_text(progress)
                if task.get("status") == "收尾中":
                    detail += "（收尾中）"
            elapsed = max(0, int(now - float(task.get("started") or now)))
            time_text = (
                f"{elapsed // 60} 分 {elapsed % 60} 秒"
                if elapsed >= 60
                else f"{elapsed} 秒"
            )
            lines.append(
                f"{index}. JM{task.get('id')} {title}{force} — {detail}"
                f"（{time_text}）"
            )
        return "\n".join(lines)

    @staticmethod
    def _task_progress_text(progress: DownloadProgress) -> str:
        if progress.chapter_index > 0 and progress.chapters_total > 0:
            chapter = f"第 {progress.chapter_index}/{progress.chapters_total} 章"
        else:
            chapter = "章节未知"
        if progress.chapter_pages_total > 0:
            return (
                f"{chapter} · 页 {progress.chapter_pages_done}/"
                f"{progress.chapter_pages_total}"
            )
        return f"{chapter} · 已下载 {progress.chapter_pages_done} 页"

    #  消息格式

    def _format_info(self, variables: dict) -> str:
        # 固定格式：ID 行 + 前 3 个章节 + 汇总（不再使用消息模板）
        chapters = variables.get("chapter") or []
        lines = [f"ID　JM{variables.get('id', '')}"]
        lines.extend(str(item) for item in chapters[:3])
        lines.append(f"　　{variables.get('chapter_summary', '')}")
        return "\n".join(lines)

    def _info_variables(
        self,
        album_id: int,
        info: AlbumInfo,
        all_downloaded: bool = False,
    ) -> dict:
        def text(value, default: str = "未知") -> str:
            raw = str(value or "").strip()
            return raw or default

        def date_text(value) -> str:
            raw = text(value)
            return "未知" if raw == "0" else raw

        def join_list(values, default: str = "无", limit: int = 10) -> str:
            items = [str(item).strip() for item in (values or []) if str(item).strip()]
            if not items:
                return default
            if len(items) > limit:
                return "、".join(items[:limit]) + f" …等{len(items)}个"
            return "、".join(items)

        chapter_items = [
            chapter for chapter in (info.chapters or []) if isinstance(chapter, dict)
        ]
        # 单章节本子的 pname 往往等于完整本子标题；下载消息不显示本子名称，
        # 多章节仍用每章自己的标题
        single_chapter = len(chapter_items) == 1
        # 所有章节合并到 {chapter}：有几章就输出几行，不写死前 5 章
        chapter_lines: list[str] = []
        for chapter in chapter_items:
            index = str(chapter.get("index") or "").strip()
            pages = int(chapter.get("pages", 0) or 0)
            # 页数固定 3 位，不足补 0（第001章 - 010页）
            page_text = f"{pages:03d}页" if pages > 0 else "页数未知"
            flag = all_downloaded or chapter.get("downloaded") is True
            mark = "√" if flag else "×"
            name = "" if single_chapter else str(chapter.get("name") or "").strip()
            title = f" {name}" if name else ""
            # [√]/[×] 紧贴章节文字：宽度与 ID+全角空格、汇总两全角空格一致
            chapter_lines.append(
                f"[{mark}]第{index}章 - {page_text}{title}"
            )

        total_pages = f"{info.page_count:03d}" if info.page_count > 0 else "未知"
        chapter_count = f"{info.chapter_count:03d}"
        return {
            "id": str(info.id or album_id),
            "title": self._message_title(info),
            "author": info.author.strip() or "未知",
            "chapter": chapter_lines,
            "chapters": chapter_count,
            "chapter_summary": f"共 {chapter_count} 章 - {total_pages} 页",
            "url": text(info.url),
            "pub_date": date_text(info.pub_date),
            "update_date": date_text(info.update_date),
            "views": text(info.views),
            "likes": text(info.likes),
            "comments": str(info.comments),
            "tags": join_list(info.tags),
            "actors": join_list(info.actors),
            "works": join_list(info.works),
            "description": text(info.description, "无"),
        }

    @staticmethod
    def _message_title(info: AlbumInfo) -> str:
        # 消息中优先显示含中文的 oname，否则用完整标题
        title = pick_display_name(info.oname, info.name)
        return title or "未知"

    #  并发控制

    def _get_semaphore(self, config: dict) -> asyncio.Semaphore:
        # 按配置限制同时下载的漫画数；配置变化时重建
        limit = max(1, parse_int(config.get("jm_max_concurrent"), 2))

        if self._semaphore is None or self._semaphore_limit != limit:
            self._semaphore = asyncio.Semaphore(limit)
            self._semaphore_limit = limit

        return self._semaphore
