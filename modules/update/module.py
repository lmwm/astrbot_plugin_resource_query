# 插件更新模块
#
# 两种触发方式：
#   - 聊天 `/query update`：总是强制更新（不比较版本号），整个过程写入一条流式消息
#   - 自动：AstrBot cron 回调，只比较版本号，有新版本才更新，结果写日志并通知会话
#
# 当前版本读插件目录的 metadata.yaml；不保存、也不读取提交号状态。
# 日志：plugin_data/<插件>/logs/update.log（追加，每行带时间戳，运行间有分割线）。

from __future__ import annotations

import asyncio

from astrbot.api.event import MessageChain

from ...common.module_log import log_separator, module_logger
from ...common.utils import parse_int
from ...core.module import ModuleBase
from ...core.streaming import deliver_text_stream
from .config import CONFIG_FIELDS, CONFIG_GROUPS
from .schedule import UpdateSchedule
from .updater import check_update, do_update, get_current_version, reload_plugin

logger = module_logger("update")

# 6.60.0 起不再使用消息模板；旧 config.json 里的模板键在加载时清理
_REMOVED_CONFIG_KEYS = (
    "message_checking",
    "message_found",
    "message_done",
    "message_error",
)


class UpdateModule(ModuleBase):
    # 插件更新模块

    #  默认配置（来自 config.py）

    config_fields = CONFIG_FIELDS
    config_groups = CONFIG_GROUPS

    def __init__(self, plugin_dir, plugin_name: str) -> None:
        super().__init__(plugin_dir, plugin_name)
        self._lock = asyncio.Lock()
        self._schedule: UpdateSchedule | None = None
        # 最近一次 /query update 的会话，供定时更新成功后发送消息
        self._last_session = ""

    #  元信息

    @property
    def module_name(self) -> str:
        return "update"

    @property
    def module_title(self) -> str:
        return "插件更新"

    @property
    def module_icon(self) -> str:
        return "⇧"

    @property
    def module_desc(self) -> str:
        return "从 GitHub 检查并更新插件自身"

    #  生命周期

    async def on_load(self) -> None:
        # 插件加载完成后清理旧模板配置并注册定时更新
        await super().on_load()
        self._cleanup_removed_config()
        self._schedule = UpdateSchedule(
            self._context, self._plugin_name, self._run_scheduled
        )
        await self._sync_schedule()

    async def on_unload(self) -> None:
        if self._schedule is not None:
            await self._schedule.clear()

    def _cleanup_removed_config(self) -> None:
        removed = [
            key
            for key in _REMOVED_CONFIG_KEYS
            if key in self._config_store.user_keys()
        ]
        if removed:
            self._config_store.remove_values(removed)
            logger.info(f"已清理过期的 update 配置项：{'、'.join(removed)}")

    async def _sync_schedule(self) -> None:
        if self._schedule is None:
            return

        config = self.load_module_config()
        await self._schedule.sync(
            enabled=bool(config.get("schedule_enabled")),
            cron_expression=str(config.get("schedule_cron") or "").strip(),
        )

    def get_commands(self) -> list[dict]:
        return [{"name": "query update", "desc": "检查并更新插件（总是重装）"}]

    async def handle_command(self, command: str, args: list[str], event):
        # 聊天触发：总是强制更新，不比较版本号；整个过程写进一条流式消息
        if command != "update":
            return

        self._last_session = str(event.unified_msg_origin or "")

        async def produce(writer):
            await self._execute("chat", force=True, emit=writer.write)

        yield await deliver_text_stream(event, produce)

    #  执行体

    async def _run_scheduled(self) -> None:
        # 定时触发：只按版本号判断，结果写入日志并通知配置的会话
        try:
            await self._execute("schedule", force=False)
        except Exception as e:  # noqa: BLE001
            logger.error(f"定时更新任务异常：{type(e).__name__}: {e}")

    async def _execute(self, trigger: str, force: bool, emit=None) -> dict:
        # 同一把锁避免定时任务与手动更新并发重装
        async with self._lock:
            config = self.load_module_config()
            proxy = str(config.get("proxy") or "").strip()
            retries = parse_int(
                config.get("max_retries"),
                parse_int(self._config_store.default_values().get("max_retries"), 0),
            )
            current = get_current_version()

            trigger_name = "聊天指令" if trigger == "chat" else "定时任务"
            result_names = {
                "ok": "成功",
                "skip": "跳过（版本未变化）",
                "error": "失败",
                "reload_failed": "失败（重载失败）",
                "exception": "失败（异常）",
            }

            def end(result: str, error: str = "") -> None:
                # 本次运行的结束分割线
                detail = f"{trigger_name}结束：{result_names.get(result, result)}"
                if error:
                    detail += f"，原因：{error}"
                log_separator(logger, detail)

            async def say(text: str) -> None:
                # 只有聊天触发且平台有流式/普通消息出口时才输出
                if emit is not None and text:
                    await emit(text)

            log_separator(logger, f"{trigger_name}开始：当前版本 v{current}")

            try:
                # 先回应指令，再开始联网检查
                await say(f"正在检查更新...\n  当前版本: v{current}\n")

                check = await check_update(proxy, retries, force=force)
                if check.get("error"):
                    error = str(check["error"])
                    logger.error(f"检查更新失败：{error}")
                    error_text = f"更新失败:\n  {error}\n"
                    await say(error_text)
                    end("error", error)
                    return {"ok": False, "message": error_text}

                latest = str(check.get("latest") or "")
                remote_commit = str(check.get("remote_commit") or "")
                has_update = bool(check.get("has_update"))
                logger.info(
                    f"检查完成：本地 v{current} → 远端 v{latest or '未知'}，"
                    f"远端提交 {remote_commit[:7] or '未知'}，"
                    f"需要更新：{'是' if has_update else '否'}"
                )
                await say(
                    f"版本: v{current} → v{latest or '未知'}\n"
                    f"commit: {remote_commit[:7] or '未知'}\n"
                )

                if not force and not has_update:
                    logger.info("版本号未变化，跳过更新")
                    end("skip")
                    return {"ok": True, "message": ""}

                await say("正在下载并替换插件文件…\n")
                result = await do_update(proxy, retries, sha=remote_commit)
                sha = str(result.get("sha") or "")
                logger.info(
                    f"源码归档已替换：提交 {sha[:7] or '未知'}，结果 {'成功' if result.get('ok') else '失败'}"
                )

                if not result.get("ok"):
                    error = str(result.get("error") or "")
                    logger.error(f"更新插件文件失败：{error}")
                    error_text = f"更新失败:\n  {error}\n"
                    await say(error_text)
                    end("error", error)
                    return {"ok": False, "message": error_text}

                # 文件已替换：重读插件目录版本，current 表示本地更新后的版本
                current = get_current_version()
                logger.info(f"本地版本已更新为 v{current}")

                # 重载会卸载当前插件，先记录再发起
                logger.info("开始重载插件")
                await say("正在重载插件…\n")

                reload = await reload_plugin(self._context)
                if not reload.get("ok"):
                    error = str(reload.get("error") or "")
                    logger.error(f"插件重载失败：{error}")
                    error_text = f"更新失败:\n  {error}\n"
                    await say(error_text)
                    end("reload_failed", error)
                    return {"ok": False, "message": error_text}

                logger.info("插件重载成功")
                end("ok")

                done_text = (
                    f"更新完成...\n"
                    f"  当前版本 v{current}\n"
                    f"  commit: {sha[:7] or '未知'}\n"
                )
                await say(done_text)
                if trigger == "schedule":
                    await self._send_scheduled_message(config, done_text)
                return {
                    "ok": True,
                    "message": done_text if emit is None else "",
                }
            except Exception as e:  # noqa: BLE001
                error = f"{type(e).__name__}: {e}"
                logger.error(f"更新过程出现异常：{error}")
                error_text = f"更新失败:\n  {error}\n"
                await say(error_text)
                end("exception", error)
                return {"ok": False, "message": error_text}

    async def _send_scheduled_message(self, config: dict, text: str) -> None:
        # 定时更新成功后，把完成消息发送到配置或最近一次指令的会话
        target = str(config.get("notify_session") or "").strip() or self._last_session
        if not target:
            logger.warning(
                "定时更新成功，但没有通知会话（未配置且本次启动后没有 /query update）"
            )
            return
        if self._context is None:
            logger.warning("定时更新成功，但上下文不可用，无法发送消息")
            return

        try:
            await self._context.send_message(target, MessageChain().message(text))
            logger.info(f"定时更新成功，已发送完成消息到会话：{target}")
        except Exception as e:  # noqa: BLE001
            logger.error(f"定时更新成功，但发送完成消息失败：{type(e).__name__}: {e}")

    #  Views 接口

    def config_payload(self, config: dict) -> dict:
        # 额外返回当前版本号，供 Views 展示
        config["current_version"] = get_current_version()
        return config

    def accept_config_payload(self, payload: dict, config: dict) -> dict:
        # 只接受用户配置中存在的键，避免把 current_version 等只读字段写回
        known = {field["key"] for field in self.get_config_fields()}
        return {k: v for k, v in payload.items() if k in known}

    async def api_save_config(self):
        # 保存后立即按新配置重排定时任务
        response = await super().api_save_config()
        await self._sync_schedule()
        return response

    async def api_reset_config(self):
        # 恢复默认后同样重排定时任务
        response = await super().api_reset_config()
        await self._sync_schedule()
        return response
