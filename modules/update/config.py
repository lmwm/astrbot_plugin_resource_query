# 插件更新模块配置
#
# 模块设置字段；用户的改动保存在 plugin_data 的 config.json。
# 更新过程与结果由代码按固定格式流式发送，不再使用消息模板。

# 配置字段（key -> label / type / hint / default）
CONFIG_FIELDS = {
    "proxy": {
        "label": "GitHub 代理",
        "type": "text",
        "hint": "留空则不使用代理，默认 https://gh-proxy.com/",
        "default": "https://gh-proxy.com/",
    },
    "max_retries": {
        "label": "重试次数",
        "type": "int",
        "hint": "网络请求失败时的重试次数",
        "default": 3,
    },
    "schedule_enabled": {
        "label": "自动更新",
        "type": "bool",
        "hint": "按下面的时间自动更新",
        "default": True,
    },
    "schedule_cron": {
        "label": "自动更新表达式（cron）",
        "type": "text",
        "hint": "五段式，例如 0 4 * * * 表示每天 04:00",
        "default": "0 4 * * *",
    },
    "notify_session": {
        "label": "定时更新通知会话",
        "type": "text",
        "hint": "unified_msg_origin；留空则用最近一次 /query update 的会话，都没有则不发送",
        "default": "",
    },
}

# 更新模块没有需要分组显示的配置页
CONFIG_GROUPS = []
