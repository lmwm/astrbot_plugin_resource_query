## v6.61.5 (2026-12-10)

### 变更

- **JM 下载开始行对齐期望格式**：去掉「开始下载」行重复的 JM ID，改为 `开始下载（001 章 / 225 页）…`；下载进度第一行前留一个空行，与用户期望的消息排版一致。

### 验证

- `compileall` 通过；`ruff check .` 15 条存量无新增。

## v6.61.4 (2026-12-10)

### 变更

- **update 版本对比行统一缩进**：`版本：` / `提交：` 两行也加全角缩进，与检查中、完成状态的字段列一致。

### 验证

- `compileall` 通过；`ruff check .` 15 条存量无新增。
- 实机 `query update` 6.61.3→6.61.4（`b0052f3`）重载成功，版本对比与完成状态的字段行缩进一致。

## v6.61.3 (2026-12-10)

### 变更

- **流式消息文字对齐**：JM 下载进度中的章节、页数与百分比统一按 3 位补零（如 `第 001/001 章 · 页 001/026（003%）`），开始下载与完成消息的章节/图片数也对齐；update 的状态行改为全角缩进与全角冒号（`　版本：` / `　提交：`），视觉更整齐。

### 验证

- `compileall` 通过；`ruff check .` 15 条存量无新增。
- 实机 `jm -F 1200169`：进度行为 `下载中：第 001/001 章 · 页 001/026（003%）`，开始/完成数量也按 3 位补零。
- 实机 `query update`：状态行使用 `　版本：` / `　提交：` 全角缩进与冒号。

## v6.61.2 (2026-12-10)

### 变更

- **JM 下载进度去掉重复的 JM ID**：进度行改为 `下载中：第 x/y 章 · 页 a/b（z%）`；漫画信息开头已经有 ID，不再重复携带。

### 验证

- `compileall` 通过；`ruff check .` 15 条存量无新增。
- 实机 `jm -F 1200169`：进度行输出 `下载中：第 1/1 章 · 页 001/026（3%）` 等，不再携带 JM ID。

## v6.61.1 (2026-12-10)

### 变更

- **JM 下载消息不再显示漫画名称**：漫画信息中单章节行只显示 `[√]第001章 - 026页`，不再附加本子标题；多章节仍保留各章节标题。下载进度与完成消息本来只带 JM ID，不含漫画名称。

### 验证

- `compileall` 通过；`ruff check .` 15 条存量无新增。
- 实机 `query update` 6.61.0→6.61.1（`1787eb5`）重载成功；`jm 1200169` 输出 `[√]第001章 - 026页`，不再附加漫画名称。

## v6.61.0 (2026-12-10)

### 变更

- **JM 下载流式消息增加进度**：新增 `_ProgressReporter`，按章节与 25% 阈值节流输出 `下载中：JM<ID> 第 x/y 章 · 页 a/b（z%）`，避免逐页刷屏；多任务并发时带 JM ID 区分。
- **更新模块流式反馈优化**：新增「正在下载并替换插件文件…」「正在重载插件…」阶段；`core/streaming.py` 过滤空分片与连续重复分片，减少重复行。
- **流式消息逻辑保持不变**：QQ 官方私聊 C2C 原生流式，其他平台/群聊收集为一条普通消息。

### 验证

- `compileall` 通过；`ruff check .` 15 条存量无新增。
- 实机 `jm -F 1200169`：流式消息依次输出开始下载、5 档进度（3% / 26% / 50% / 76% / 100%）与下载完成（26 张图片）。
- 实机 `query update`：6.60.0→6.61.0（`7684b58`）重载成功；新 update 模块输出包含「正在下载并替换插件文件」「正在重载插件」「更新完成」阶段。

## v6.60.0 (2026-12-10)

### 变更

- **JM 与 update 模块改用单条流式消息**：新增 `core/streaming.py`，把异步文本生产者接到 AstrBot 的 `STREAMING_RESULT`。QQ 官方私聊（C2C）走原生流式，其余平台/群聊自动收集为一条普通消息，不再连续发送多条。
- **移除 JM / update 的消息模板**：删除两个模块 `config.py` 里的 template 字段与「消息模板」配置页；旧 `config.json` 中的模板键在加载时清理。JM 的消息固定为「正在查询 → 漫画信息 → 必要时确认 → 开始下载 → 下载完成/失败/取消」，update 固定为「正在检查 → 版本对比 → 更新完成/失败」。
- JM 的漫画信息固定显示 `ID　JM{id}`、前 3 章与汇总行；章节标记、简短名、页数补零等原有格式保持不变。

### 验证

- `compileall` 通过；`ruff check .` 15 条存量无新增。
- `.tmp/test_streaming.py` 通过：支持流式与不支持流式两条路径均按预期产出文本。
- 实机 `query update` 6.59.1→6.60.0（`b789833`）重载成功；`jm 1200169`、`jm -F 1200169` 流式输出正常（webchat 分片显示，QQ 官方私聊 C2C 使用原生流式）。
- 部署目录 `metadata.yaml` 为 6.60.0；JM/update 的模板字段已从配置移除，旧 `config.json` 模板键在加载时清理。

## v6.59.1 (2026-12-10)

### 变更

- **消息支持平台改为官方 QQ 机器人与个人微信**：`metadata.yaml` 的 `support_platforms` 由 `aiocqhttp`（OneBot v11）改为 `qq_official`（官方 QQ 机器人）与 `weixin_oc`（个人微信机器人）。

### 验证

- `metadata.yaml` 解析通过，`support_platforms` 为 `["qq_official", "weixin_oc"]`；`compileall` 通过；`ruff check .` 15 条存量无新增。
- 实机 `query update` 6.59.0 → 6.59.1（`99b38b3`）重载成功；部署目录 `metadata.yaml` 的 `support_platforms` 为 `qq_official`、`weixin_oc`。

## v6.59.0 (2026-12-10)

### 变更

- **jmcomic 升级到 2.7.14**：`requirements.txt` 由 `jmcomic==2.7.11` 改为 `jmcomic>=2.7.14`，参考仓库 `References/JMComic-Crawler-Python` 同步检出 `v2.7.14`。2.7.12–2.7.14 的域名重试、章节完整性校验与工作目录不可写修复由库内部生效，本插件使用的 `download_album_async` / `JmAsyncDownloader` / `manifest` 接口不变。
- **依赖版本检查支持最低版本约束**：`core/dependencies.py` 由只识别 `==` 扩展为同时识别 `==` 与 `>=`；已装版本低于下限时按 `requirements.txt` 补装，日志会显示「需要 >=2.7.14，当前 2.7.11」。
- 文档同步：README、QUICKSTART、`Guides/` 系列把 jmcomic 版本基准更新为 2.7.14。

### 验证

- `compileall` 通过；`ruff check .` 15 条存量无新增。
- `.tmp/test_dependencies.py` 14/14：`>=` 版本判定、requirements 解析与冲突描述通过。
- `.tmp/test_option_214.py` 通过：运行环境 jmcomic 2.7.14 下 `JmAsyncDownloader`、`download_album_async` 存在，`load_option` 构造成功（`base_dir` 正确、`log=false`、图片并发 20）。
- `.tmp/test_jm_214_download.py` 通过：jmcomic 2.7.14 真实下载 `JM 1200169` 共 26 张，`manifest` 图片顺序正常。
- 运行环境 `jmcomic` 已升至 2.7.14（删除旧 `jmcomic-2.7.11.dist-info`，`curl_cffi` 0.16.3 正常）。
- 实机 `query update` 6.58.1 → 6.59.0（`bf481c9`）重载成功；`jm help`、`jm 1200169` 实测正常（26 页，已下载标记正确）。

## v6.58.1 (2026-11-11)

### 变更

- **update 模块默认模板对齐当前设置**（承接 v6.58.0 的 JM 默认配置对齐）：
  - 「检查中提示」默认补上「　当前版本: v{current}」行
  - 「检测结果」默认的 commit 行去掉行首缩进，与当前使用的一致
  - 「更新完成消息」默认补上「　commit: {latest_sha7}」行
  - 「恢复默认」与全新安装得到的消息模板与改动前一致

## v6.58.0 (2026-11-11)

### 变更

- **默认配置对齐当前实际使用的设置**（`恢复默认` 与全新安装得到的配置与改动前一致）：
  - 「漫画信息」模板改为 3 个 `{chapter}` 槽位（`ID　JM{id}` + 3 行章节 + 2 个全角空格缩进的汇总行）
  - 「缺少运行依赖」模板改为单行 `缺少运行依赖：{deps}`
  - 下载参数默认图片并发由 10 改为 20（`option.default.yaml` 的 `download.threading.image`）
- **「输出下载日志」默认关闭**：`option.default.yaml` 的 `log` 由 true 改为 false；已安装环境的 `option.yaml` 同步改为 `log: false`，重载后即不再输出 jmcomic 下载日志（需要时可在「模块设置」页重新开启）

## v6.57.3 (2026-11-11)

### 修复

- **模板框的空行按「最后一个字到边框」计算**：上一版高度 = 内容 + 一行行高，但内容高度里已含 12px 下内边距，文字下方实际留了「一行 + 内边距」≈1.6 行，看着像两行；现在从预留的一行里扣掉下内边距，单行模板框 67.8px → 55.8px，文字下方净空恰为一行（20.8px）

## v6.57.2 (2026-11-11)

### 变更

- **模板框高度改为「内容 + 一行空行」**：单行模板不再撑到 88px，而是内容高度加一行留白（约 68px），多行模板同样只多出一行；两框仍取较高一侧保持等高，内容与文字都不贴底
- 量内容高度时先把高度收到 0 再读 `scrollHeight`，避免 textarea 默认行数把高度垫高

## v6.57.1 (2026-11-11)

### 修复

- **消息模板编辑框不再自动软换行**：`.config-textarea` 的 `white-space: pre-wrap` 会让长行在编辑框内折行，与右侧预览框（`pre`）行为不一致，编辑区一行会被拆成多行显示；现固定为 `pre`，长行横向滚动，所见即一行

## v6.57.0 (2026-11-11)

### 变更

- **模板编辑框与预览框自动增高并保持等高**：「模板编辑」「预览效果」不再固定高度，按内容行数自动撑开，两框取较高一侧保持等高；「模块设置 → 消息模板」与账号编辑窗内的消息模板都生效
- 并排两列与窄屏单列布局都适用；切换模块、切换标签、改窗口尺寸后自动重算
- 预览框的横向滚动条占位已计入高度，长行不再压掉最后一行

## v6.56.0 (2026-11-11)

### 变更

- **新增 `/jm help`（`-h` / `--help`）**：显示完整用法，包括多 ID、`-F`、`-y`、`-c` 与 `LS`
- **同步文档与帮助**：README / QUICKSTART / PLUGIN_GUIDE 对齐 6.53–6.55 的二次确认、`-c` 清除、取消消息带 ID、多 ID 并发、全角空格排版与 6 条消息模板

## v6.55.0 (2026-11-11)

### 变更

- **`/jm cancel` 改为 `/jm -c [漫画ID]`**（保留 `cancel` / `stop` 别名）：清除指定任务；不带 ID 时清除全部，当前图片完成后停止
- **取消完成消息带任务 ID**：新增模板 `message_cancelled`（默认 `已取消下载：JM{id}`），多任务并行时能区分是哪一个任务被取消
- **支持一次解析多个漫画 ID**：`/jm 1200169/125603`，或空格分隔 `/jm 1200169 125603`；每个 ID 各自建立下载任务，按 `jm_max_concurrent` 排队，消息经队列汇总后逐条发送（间隔 1 秒）
- 多 ID 支持 `-F` / `-y`；`-c` 也支持 `1200169/125603` 一次清除多个

## v6.54.0 (2026-11-11)

### 变更

- **新增 `/jm cancel [漫画ID]`（别名 `/jm stop`）**：取消指定漫画的下载；不带 ID 时取消全部任务；在下一张图片进度回调时中断，任务从 `/jm LS` 列表移除
- 取消请求优先于库返回的错误：失败消息显示「下载已取消」而不是「部分图片下载失败」；取消晚于下载完成时仍按完成处理
- **确认没有超时**：大章节确认阶段不占用任务或后台等待，不回复就不会下载；之后随时可再发 `/jm -y <ID>` 确认

## v6.53.0 (2026-11-11)

### 变更

- **章节汇总补零并用 `-` 连接**：`共 011 章 - 026 页`（章节数与页数均固定 3 位）
- **超过 10 章需二次确认**：查询信息后若章节数大于 10 且尚未下载，只发确认消息、不启动下载；回复 `/jm -y <ID>`（强制重下用 `/jm -F -y <ID>`）后才继续
- 新增模板 `message_confirm`（大章节确认），变量 `chapters`（3 位）、`command`；`-y` 可与 `-F` 任意顺序组合
- 已下载的漫画不触发确认，直接按原流程结束

## v6.52.0 (2026-11-11)

### 变更

- **章节标记后不再留空格**：`[√]第001章 - 026页 ...`。`[√]` 与 `ID` + 全角空格、汇总行两个全角空格的宽度同为 4 个半角，`J` / `第` / `共` 起点一致；此前标记后加空格反而把「第」推到第 5 格

## v6.51.0 (2026-11-11)

### 修复

- **连续半角空格被聊天客户端折叠**：网页预览按等宽字体并保留空格，实机聊天客户端用比例字体且会把连续 ASCII 空格压成一个，导致 ID 对齐与汇总缩进失效；ID 后与汇总行缩进改用全角空格（U+3000，宽度等于一个汉字、不会被折叠），旧模板加载时自动迁移

## v6.50.0 (2026-11-11)

### 变更

- **多余章节槽位整行删除**：模板里 `{chapter}` 的个数多于实际章节数时，多出的槽位连同所在整行删除，不再留下空行

### 说明

- AstrBot 管理页的「预览效果」只把 `{chapter}` 替换成静态示例值，不会按出现次数取章，也不执行下载状态、简短名、缩进与空行处理；预览与实际发送不一致属于前端预览机制限制，以实际发送为准

## v6.49.0 (2026-11-11)

### 变更

- **章节行不再显示章节 ID**：移除 `（id: ...）`，章节 ID 仍保存在 `info.json`
- **章节标记后留一个空格**：`[√] 第001章 - 010页 标题`，与目标排版一致
- **汇总行缩进**：默认模板 `共 N 章 · M 页` 前缩进 5 格，对齐到章节内容下方
- `ID` 后补三格，与 `[√] ` 的宽度一致
- 旧模板加载时自动调整 ID 与汇总行格式

## v6.48.0 (2026-11-11)

### 变更

- **ID 行补两格与章节标记对齐**：`ID JM{id}` 改为 `ID  JM{id}`，宽度与 `[√]` / `[×]` 一致；旧模板加载时自动补空格（已符合时不再写回）

## v6.47.0 (2026-11-11)

### 变更

- **章节标记改用半角方括号**：`【√】` / `【×】` 改为 `[√]` / `[×]`，宽度更接近 `ID`，行首对齐更整齐；章节行格式 `[√]第001章 - 120页 标题（id: 1156509）`

## v6.46.0 (2026-11-11)

### 变更

- **单章节消息改用简短名**：单章节本子的 `episode_list` 章节名 `pname` 往往等于完整本子标题（1156509 实测），消息改用 `oname` 优先的简短名，与下载目录名一致；多章节仍使用每章自己的标题
- **章节标记移到行首**：`【√】` / `【×】` 放在章节行开头，与 `ID` 行左对齐，例如 `【√】第001章 - 120页 小小的天使降临到我家中。（id: 1156509）`

## v6.45.0 (2026-11-11)

### 修复

- **`.yaml` 配置读取报错**：jmcomic 的 `JmOption.from_file` 按后缀只接受 `.yml` / `.json` / `.pickle`，`option.yaml` 会抛 `AssertionError: unknown mode: 'yaml'`；改为先读取 YAML 内容，再用 `JmOption.construct(dict)` 构造，不再依赖文件后缀

### 变更

- **jmcomic 升级到 2.7.11**：`requirements.txt` 锁定 2.7.11；参考仓库 `References/JMComic-Crawler-Python` 检出 `v2.7.11`。2.7.11 移除 `commonX` 依赖、新增异步网页客户端与 `auth` 登录，本插件使用的接口不变
- 已在 2.7.11 上验证 `option.yaml` 读取与真实下载（1200169，26 张）

## v6.44.0 (2026-11-10)

### 变更

- **`{chapter}` 改为按出现次数取章**：模板里写几个 `{chapter}` 就依次显示第 1、2、3…章；超出实际章节数的槽位留空。不再是一个变量一次输出全部章节，也不再写死 5 章
- 默认模板仍是一个 `{chapter}`（显示第一章），需要多章时复制该变量
- 变量说明与预览示例更新：`{chapter}` 为「每出现一次输出下一章」

## v6.43.0 (2026-11-10)

### 变更

- **章节改为单一 `{chapter}` 变量**：删除 `chapter_1`…`chapter_5`，一个 `{chapter}` 按实际章节数自动展开，每章一行（含标题/ID/页数/下载标记），不再写死前 5 章
- 默认模板改为 `ID JM{id}\n{chapter}\n{chapter_summary}`
- 旧模板迁移：`{chapter_pages}` / `{chapter_list}` / `{chapter_1}` → `{chapter}`，`{chapter_2}`…`{chapter_5}` 删除；`{authors}` → `{author}`，`{pages}` / `{chapters}` / `{cover}` 删除

## v6.42.0 (2026-11-10)

### 变更

- **章节改为逐章变量**：删除 `chapter_pages` / `chapter_list`，改为 `chapter_1`…`chapter_5`，每个变量显示一章：`第001章 - 010页 【√】 标题（id: 123）`；不足的变量为空字符串
- **默认模板只显示第一章**：`message_info` 默认 `ID JM{id}\n{chapter_1}\n{chapter_summary}`；需要多章时在模板里自行添加 `{chapter_2}`…`{chapter_5}`，不再一次输出 5 章
- **精简变量**：删除重复或仅 URL 的变量 `authors` / `pages` / `chapters` / `cover`；`title` / `author` / `url` / 日期 / 计数 / 标签 / 人物 / 作品 / 简介仍保留
- 旧模板里的 `{chapter_pages}` / `{chapter_list}` 加载时替换为 `{chapter_1}`，`{authors}` 替换为 `{author}`，`{pages}` / `{chapters}` / `{cover}` 删除

## v6.41.0 (2026-11-10)

### 变更

- **`chapter_list` 与 `chapter_pages` 统一数据源**：两者都从 `info.json` 的 `chapters` 生成；`chapter_list` 每章一行包含页数、下载标记、标题与章节 ID（`第001章 - 010页 【√】 标题（id: 123）`），最多 20 章，超过显示「…其余 N 章」
- `chapter_pages` 保持前 5 章精简格式（只有页数与下载标记），默认漫画信息仍用它
- `chapter_list` 不再依赖旧的 `chapter_lines` 字符串；下载标记与 `chapter_pages` 一致

## v6.40.0 (2026-11-10)

### 变更

- **配置文件名改为 `option.yaml`**：原 `config/jm/option.yml` 在加载时自动改名为 `option.yaml`；数据根下的旧 `option.yaml` / `option.yml` 也会迁移到 `config/jm/`
- **默认值只保留一份**：删除 `option_default.py` 与 `Scripts/gen_option.py`，默认配置唯一来源改为 `modules/jm/option.default.yaml`；`option.py` 与 `config.py` 都从它读取
- `option.default.yml` 重命名为 `option.default.yaml`；首次加载、恢复默认与删除后重建都使用这份模板

## v6.39.0 (2026-11-10)

### 变更

- **漫画信息与下载完成合并为同一条消息**：删除 `message_done` 模板，下载前后都发送「漫画信息」；每章行尾标记由下载状态决定——已下载 `【√】`、未下载 `【×】`
- **本地已下载只发一条**：信息里所有章节显示 `【√】`，不再追发第二条
- **未下载**：先发章节 `【×】` 的信息，下载完成后再发同一条模板，章节变为 `【√】`
- **收到指令简化**：`message_received` 默认改为「正在查询 JM{id}…」
- 删除模板变量 `chapter_pages_done`；旧 `message_done` 配置加载时自动清理

## v6.38.0 (2026-11-10)

### 变更

- **`info.json` 升级为章节级结构**：新增 `schema: 2` 与 `chapters` 列表，每章保存 `id / index / name / pages / images / downloaded`；整体 `download` 段保留
- **文件作为唯一信息源**：`info.json` 完整时 `get_album_info` 完全不联网；文件缺失或为旧格式（无 `schema` / `chapters`）时从站点拉取并生成
- **`-F` 强制重建**：跳过本地文件、重新请求站点并覆盖 `info.json`，同时清除整体与每章下载标记（配合强制重下）
- **每章下载标记**：下载成功后按图片目录的 `P<序号:03>` 统计每章图片数，写入该章 `images / pages / downloaded`；漫画信息按每章标记显示【√】，未下载章节不带
- 页数仍只预取前 5 章，其余章节在下载完成时补齐实际页数

### 说明

- 6.37.0 及更早生成的 `info.json` 没有章节结构，首次 `/jm` 会被视为不完整并从站点重建一次

## v6.37.0 (2026-11-10)

### 变更

- **完成标记移到章节行**：不再在 ID 行加下载状态；已下载时漫画信息的章节行尾显示 `【√】`，未下载时不显示；完成消息的所有章节行尾同样为 `【√】`；删除 `status_mark` 变量
- **消息间隔 1 秒**：一次请求的多条消息（收到指令 / 漫画信息 / 下载完成）之间固定延迟 1 秒，避免扎堆发送
- **移除消息图标**：`🆔` 改为文字 `ID`（`ID JM{id}`）；失败消息与缺少依赖消息去掉 `×` 前缀，改为「失败：」「缺少运行依赖：」；默认模板不再使用 emoji（仅保留识别旧模板的迁移常量）

## v6.36.0 (2026-11-10)

### 变更

- **√ 改到行尾**：完成消息的章节行改为 `第001章 - 031页 √`，配合页数 3 位补零保持行尾对齐，不再把 √ 放在行首
- **已下载不再连发两条**：信息消息的 ID 行尾新增下载状态标记（`√` 已下载 / `×` 未下载，模板变量 `status_mark`）；本地已下载时只发这一条信息，不再追发完成消息
- 未下载时：信息消息 ID 行显示 `×`，下载完成后发完成消息（ID 行 `√`、章节行尾 `√`）
- `message_done` 默认改为 `🆔 JM{id} {status_mark}\n{chapter_pages_done}\n{chapter_summary}`；`chapter_pages_done` 与 `VAR_SAMPLES` 同步改为行尾 √

## v6.35.0 (2026-11-09)

### 变更

- **已下载不再单独提示**：本地已下载时直接回复「下载完成」消息，删除 `message_downloaded` 模板；旧 `config.json` 里的该键加载时自动清理
- **完成消息改为信息格式**：`message_done` 默认与 `message_info` 一致——ID + 前 5 章页数 + 总章节/页数，仅在每个章节行前加「√ 」表示已下载完成
- **页数补零**：每章页数固定 3 位（`第001章 - 010页`），总页数同样按 3 位补足（`026 页`，超过 3 位不截断）；新增模板变量 `chapter_pages_done`
- **配置页合并**：「下载调度」页删除，`jm_max_concurrent`（同时下载任务数）并入原「下载参数」页，该页更名为「模块设置」；「恢复本页默认」会同时重置任务数与该页的 option 表单字段

## v6.34.0 (2026-11-09)

### 变更

- **新指令流程**：收到指令 → 回复「已收到指令，正在查询」→ 查询漫画信息并发送 → 判断是否已下载（是则回复已下载并结束）→ 未下载则继续下载 → 回复「下载完成 · 共 N 页」；任务在结束时清理
- **已下载判定改为图片数**：下载成功时在 `info.json` 写入 `download` 完成标记（`completed / images / pages / at`）；有标记直接视为已下载，无标记的旧目录按图片数是否达到总页数判定；`-F` 跳过判定并强制重下
- **查询失败不再进入下载**：`get_album_info` 失败直接回复错误，避免先发「开始下载」再失败，也避免用错误标题创建目录
- 漫画信息改为固定发送：不再受开关控制，模板仍为 ID + 前 5 章页数 + 总章节/页数
- `/jm LS` 与 `-F` 保留；`LS` 中已下载任务短暂显示「已下载」状态

### 移除

- **移除 PDF 生成与发送**：删除 `pdf.py` 与 `img2pdf` 依赖，只保留站点原图；下载目录不再生成 PDF，重新下载成功后顺带清理根目录旧 PDF
- 删除配置项 `jm_make_pdf` / `jm_send_file` / `jm_max_file_size` / `jm_jpeg_quality` / `jm_show_info` / `jm_info_after_download`，旧 `config.json` 加载时自动清理
- 删除模板 `message_start` / `message_cached` / `message_too_large` / `message_send_failed` / `message_no_pdf`；新增 `message_received` / `message_downloaded`，`message_done` 改为完成消息（带页数）

## v6.33.0 (2026-11-07)

### 变更

- **漫画信息改为分章页数格式**：不再显示标题；默认输出 ID 行、前 5 章每章页数（`第001章 - 10页`），超过 5 章时加一行省略号，最后一行「共 N 章 · M 页」（章节数在页数前）
- **前 5 章页数获取**：单章节直接用本子总页数（不发额外请求）；多章节用同一详情客户端请求前 5 章的 `get_photo_detail`，不逐章全量查询。`info.json` 新增 `chapter_pages`，缓存命中时同样可显示
- 旧完整模板与 6.32.0 三行模板会自动迁移为当前格式；标题仍完整保存到 `info.json`，只是不在聊天中显示
- 旧缓存缺少 `chapter_pages` 时，单章节用总页数补「第001章」；多章节显示「章节页数未知」，`-F` 重下后补全

## v6.32.0 (2026-11-07)

### 变更

- **漫画信息改为简短格式**：`message_info` 默认只发三行——标题、ID、页数与章节数；不再默认发送作者/链接/日期/观看/点赞/评论/标签/人物/作品/简介/章节列表，也不自动附封面图。相关变量仍保留，需要时可自行加回模板
- `jm_show_info` 标签改为「发送漫画信息」；使用本地缓存时同样发送
- 旧版本保存的完整默认模板会在加载时自动迁移为简短格式；用户自行改过的模板保持不变
- 单章节时页数即该章页数；多章节显示全本总页数与章节数（jmcomic 本子详情不返回逐章页数，逐章查询代价过大）

## v6.31.1 (2026-11-07)

### 修复

- **过期配置键未被清理**：`ConfigStore.user_values()` 只返回仍在字段定义里的键，导致 `_REMOVED_CONFIG_KEYS` 中的 `message_progress` / `message_progress_count`（以及更早的 `jm_download_dir` / `jm_dir_rule`）无法被移除。新增 `ConfigStore.user_keys()` 返回配置文件里的全部实际键，加载时按它清理

## v6.31.0 (2026-11-07)

### 变更

- **取消下载过程自动发进度消息**：删除 `message_progress` / `message_progress_count` 两个模板与 5 个进度变量；同时下载 2 个任务时不再互相干扰聊天。旧配置里的这两个键会在加载时自动清理
- **新增 `/jm LS`（不区分大小写）**：列出当前正在下载/排队/收尾的任务，显示本子 ID、标题、章节页数进度、是否强制重下与已用时；没有任务时回复「当前没有下载任务」
- 任务进度在内部记录（`DownloadProgress`），只在 `/jm LS` 时读取，不再随图片/章节完成主动发送
- `LS` 与 `-F` 可同时出现在帮助中：`/jm [-F] <ID>`、`/jm LS`

## v6.30.0 (2026-11-07)

### 变更

- **生成 PDF 改为可选、默认关闭**：新增 `jm_make_pdf`（「发送与文件」页，默认关）。关闭时只下载图片并保留原图存档，不生成 PDF、不发送文件；「下载后发送 PDF」「文件大小上限」「PDF 画质」仅在开启时生效
- **大量章节减少消息发送**：
  - 详情模板的章节列表最多展示 20 章，其余显示「…其余 N 章」，避免 100 章本子一条消息过长
  - 进度消息间隔按章节数放宽：≤10 章 5 秒、11–30 章 15 秒、31–60 章 30 秒、>60 章 60 秒；仍只在进度变化时发送，成功后补发最终快照
- **Views「恢复默认」改为按页生效**：分组页/设置页按钮只重置当前页字段（`config/reset` 支持 `group`）；JM「下载参数」页只重置 `option.yml` 的表单字段并保留手工添加的键，不再整模块全部重置
- **章节 ID 自动归位**：输入章节 ID（如 `304923`，实属本子 `304825`）时，详情展示与后续下载统一使用实际本子 ID，避免目录与 PDF 命名错位

## v6.29.0 (2026-11-07)

### 变更

- **「发送漫画信息」升级为「发送漫画详情」**：`jm_show_info` 开启后按 `message_info` 模板发送与 `jmv` 同源的完整详情（链接、全部作者、发布/更新日期、页数、章节数、观看/点赞/评论、标签、人物、作品、简介、章节列表），并在文本后单独发送封面图
- `AlbumInfo` 与 `info.json` 增加详情字段（`authors` / `description` / `pub_date` / `update_date` / `views` / `likes` / `comments` / `tags` / `actors` / `works` / `url` / `cover` / `chapter_lines`），缓存命中时也能发送详情
- `message_info` 新增模板变量：`authors`、`url`、`cover`、`pub_date`、`update_date`、`views`、`likes`、`comments`、`tags`、`actors`、`works`、`description`、`chapter_list`；原有 `id/title/author/pages/chapters` 保留
- 封面发送失败只记日志，不影响下载；旧 `info.json` 缺少新字段时对应位置显示「未知/无」，重新下载后自动补全

## v6.28.0 (2026-11-06)

### 变更

- **强制重下参数改为 `-F`**：用法 `/jm -F <ID>`（`-F` 不区分大小写），替代原来的 `<ID> redownload`；帮助、命令描述与 README 同步更新
- **`-F` 真正全量重下**：除了跳过插件的 PDF 缓存，还会把本次下载的 `option.download.cache` 临时设为 `False`，本地已有图片也会重新下载覆盖，PDF 重新生成；不带 `-F` 时仍缓存优先
- **参数位置固定**：`-F` 必须写在 ID 前（如 `/jm -F 350234`）；只写 `-F` 不带 ID 时回复用法提示

## v6.27.6 (2026-11-06)

### 变更

- **下载进度页数改为按章节统计**：新增 `chapter_index`（当前/最近章节序号）、`chapter_pages_done` / `chapter_pages_total`（本章已下载页数/总页数），不再展示全本累计页数；下载器按 `photo` 分章节计数，章节完成（`after_photo`）时把该章页数记为满
- `message_progress` / `message_progress_count` 默认文案改为「下载中：第 x/y 章 · 页 m/n」；变量表移除 `pages_done` / `pages_total`，新增章节页数变量，`chapters_done` 保留供自定义模板使用

## v6.27.5 (2026-11-06)

### 变更

- **下载成功后补发最终进度**：长下载结束时补一条最终快照（如「页 50/50 · 章节 2/2」），避免章节完成数因 5 秒节流被吞掉、看不到完成状态；本次下载一条周期进度都没发过时不补发，短下载不会多一条消息

## v6.27.4 (2026-11-06)

### 变更

- **进度首条提前到下载开始约 5 秒后**：节流计时从下载开始算起，不再等第一个图片回调；此前首个回调只记时间，首次进度最晚可能到 10 秒才发出。之后仍保持每 5 秒最多一条

## v6.27.3 (2026-11-06)

### 变更

- **JM 下载进度改为页数与章节数**：`message_progress` 默认显示「下载中：页 {pages_done}/{pages_total} · 章节 {chapters_done}/{chapters_total}」；总页数未知时改用 `message_progress_count`，显示已下载页数与章节数。变量表移除 `percent` / `done` / `total`，新增 `pages_done` / `pages_total` / `chapters_done` / `chapters_total`
- **进度发送固定每 5 秒最多一条**（此前是 2 秒 + 10% 步长）：首个图片/章节回调只记时间、不立即发送，后续回调按 5 秒间隔；章节完成（`after_photo`）与图片完成（`after_image`）共用同一节流
- 进度数据改为 `DownloadProgress` 快照（页数、章节数各自的已完成/总数）；下载器在 `before_album` 用实际 album 校正总数，`after_photo` 统计已完成章节
- **旧自定义进度模板需手动更新**：若曾在 Views 保存过使用 `{percent}` / `{done}` / `{total}` 的进度模板，升级后这些变量不再提供，请在「消息模板」里按新变量重写；未保存过自定义模板时默认值直接生效

## v6.27.2 (2026-11-06)

### 变更

- **JM 模块去重与精简**（除 `info.json` 内容变少外无行为变化）：
  - `config.py` 的 12 个下载参数默认值改为直接引用 `option_default.DEFAULT_OPTION`，消除两处维护同一数字；单行消息模板默认值由「列表 + join」改为直接字符串；模板字段 `hint` 不再重复 `变量 {...}` 列表（Views 已按 `variables` 渲染可插入标签）
  - 删除未被读取的 `AlbumInfo.description/works/actors/tags` 与 `DownloadResult.album_id/album_name/image_count/from_cache/to_dict`；`info.json` 不再写入这四个未使用字段（旧文件仍可正常读取）
  - 合并 `info.json` 的两次读盘/写盘：`save_info(info, pdf)` 一次写入漫画信息与 PDF 状态，删除 `save_pdf_state`
  - 删除 `JMService.download` 中模块永远走不到的缓存命中分支与 `force` / `cached` 参数（缓存判定由模块统一负责）；删除 `download_root` 属性、`_int`、重复的画质 clamp 与重复的 `ensure_album_root` 调用
  - 缓存命中时的「从 PDF 文件名恢复标题」下沉到 `AlbumCache`，模块不再重复解析
  - 进度百分比只由节流器计算一次，渲染回调直接接收 `percent`
  - `pdf.py` 中三次重复的「JPEG 直嵌」判定合并为 `keep_original()`，去掉与 `_convert_images` 重复的全 JPEG 快路径
  - `paths.py` 清理逻辑不再对同一路径重复 `resolve()`；目录布局注释与当前 `JM<ID>-P<序号>-<标题>` 结构对齐

## v6.27.1 (2026-11-05)

### 修复

- **自动生成字面量 `{plugin}` 目录**：`JMModule` 构造时把未展开的 `plugin_data/{plugin}/JMDownload` 直接交给服务，`AlbumPaths` 又立即建目录，导致每次加载都在 `data/plugin_data/` 下生成 `{plugin}/JMDownload`。现在构造时就展开插件名，`AlbumPaths` 也不再在构造期建目录（下载/迁移时按需创建）
- **`option.yml` 的 `dir_rule.base_dir` 被写成 `{plugin}` 字面量**：服务保存的下载根文案同样没展开，`ensure_file`/`enforce_fixed_dir`/`reset_file` 都把它当固定值写入文件。现在统一使用展开后的 `plugin_data/<插件目录名>/JMDownload`
- **「全部恢复默认」把目录规则写进 `base_dir`**：`api_reset_config` 误把 `DIR_RULE` 当 `base_dir` 参数传给 `reset_option_file`。现在 `reset_option_file` 只接受固定下载根，不再允许调用方覆盖

### 变更

- **加载时清理旧版残留**：删除 `plugin_data/{plugin}/` 空目录（含空 `JMDownload`；有文件时保留并提示），并清掉 6.27.0 已删除配置项 `jm_download_dir` / `jm_dir_rule` 的残留键
- **清理 JM 模块死代码**：移除无调用方的 `paths.list_images` / `current_image_dir`、`option.read_rule`、表单 path/rule 转换分支、`utils.normalize_proxy` / `parse_cookies`，以及已不再使用的 `LEGACY_CHAPTER_RULE` / `LEGACY_FLAT_RULES` 常量；`JMService.set_download_root` 一并删除（下载根已固定）
- **旧章节目录清理**：重新下载成功后，`JP001-<Pid>` 这类 6.14–6.19 的旧章节子目录会和其他旧布局一起清理

## v6.27.0 (2026-11-04)

### 变更

- **移除「下载路径」与「目录规则」两个配置项**：固定为 `data/plugin_data/<插件目录名>/JMDownload` 与 `JM{Aid}-P{Pindex:03}-{title}`。`option.yml` 里被改过的 `dir_rule.base_dir` / `dir_rule.rule` 在加载时强制写回固定值（日志「目录路径/规则已恢复为固定值」）
- 同步删除 `validate_dir_rule`、规则的表单/option 双向转换、路径的 `{plugin}` 展开与还原，以及相关快捷按钮与帮助弹窗

### 修复

- **「全部恢复默认」没有效果**：分组标题上的按钮原先只把默认模板填进输入框、不会保存，看起来毫无反应。现在直接调用后端 `config/reset` 并刷新页面，配置与 `option.yml` 一起重置

## v6.26.0 (2026-11-04)

### 变更

- **下载路径显示真实路径**：「下载路径」输入框显示 `plugin_data/astrbot_plugin_resource_query/JMDownload` 这样的实际值；配置里仍保存 `{plugin}` 占位符，插件改名后自动跟随（`config_payload` 展开、`accept_config_payload` 还原）
- **快捷输入按钮改为中文**：`tokens` 支持 `{label, value}` 形式，按钮显示中文说明、写入实际规则文本（如「本子ID-章节-标题」→ `JM{Aid}-P{Pindex:03}-{title}`）
- **目录规则新增「? 可用参数」帮助弹窗**：点字段名后的按钮查看全部占位符说明（本子 / 章节 / 模块扩展三组）与示例，含每个字段的含义和注意事项

## v6.25.2 (2026-11-04)

### 修复

- **`%%` 只在内存里被清理、文件未修正**：`load_module_config` 现在检测文件里的规则与规范形式不一致时回写（`%%` 残留、缺 `Bd` 前缀都会被自动纠正），避免每次加载都靠内存兜底

## v6.25.1 (2026-11-04)

### 修复

- **目录规则被写入 `%%` 后缀**：历史版本误把 f-string 转义残留写进 `option.yml`，导致规则变成 `Bd/JM{Aid}-P{Pindex:03}-{title}%%`。`_rule_for_form` / `_rule_for_option` 现统一清理 `%%`，旧文件读回后自动修正

## v6.25.0 (2026-11-04)

### 变更

- **下载路径用 `{plugin}` 占位，不再写死插件名**：默认值改为 `plugin_data/{plugin}/JMDownload`，读写配置时自动展开/还原；插件改名后无需同步修改。旧配置里写死的插件名在读取时自动换回占位符
- **目录规则表单省略 `Bd/`**：Views 只显示 `JM{Aid}-P{Pindex:03}-{title}` 这样的部分，保存时自动补回 `Bd/`；表单填 `Bd` 或不填表示图片直接放 `JM <ID>` 根
- **目录规则新增快捷输入按钮**：点击把常用片段追加到输入框（如 `JM{Aid}-P{Pindex:03}-{title}`、`{Aauthor}/{title}`）
- **下载路径新增快捷输入按钮**：`{plugin}`、`JMDownload`、`jm/漫画`
- **目录规则保存时校验**：未知占位符、Windows 非法字符、空层级、结尾斜杠、层级过多、非法补零格式都会被拒绝并提示可用字段

## v6.24.1 (2026-11-04)

### 修复

- **旧默认规则未迁移导致图片仍平铺在 `JM <ID>` 根**：`option.yml` 里 6.20–6.23 写入的默认值 `rule: Bd` 会被当作有效配置直接采用。`migrate_legacy_rule` 现同时识别 `Bd` 与 `Bd/JP{Pindex:03}-{Pid}` 两个旧默认并换成当前默认；用户自定义的规则不受影响

## v6.24.0 (2026-11-04)

### 功能

- **目录规则可在 Views「下载参数」页配置**（`jm_dir_rule` → `dir_rule.rule`，默认 `Bd/JM{Aid}-P{Pindex:03}-{title}`）：
  - `{title}` 由模块解析（优先含中文的 `oname` + 繁简转换），其余 `{Xxx}` 原样交给 jmcomic（章节 `Pid/Pindex/Pname/Ptitle`，本子 `Aid/Aname/Aoname/Atitle/Aauthor`）
  - 填 `Bd` 则图片直接放 `JM <ID>` 根；规则缺少 `Bd` 时自动补前缀；反斜杠与多余空白归一
  - 留空回退默认规则

### 说明

- 默认值从 `Ptitle` 换成 `{title}`：多章节本子首章的 `Ptitle` 常为空（实测 350234 首章标题为空），用 `{title}` 才能得到完整本子标题
- 实测：默认规则生成 `JM350234-P001-董卓 上+下/`、`JM350234-P002-董卓 上+下/`；规则改成 `Bd/{title}/P{Pindex:03}` 后生成 `董卓 上+下/P001`、`P002`

## v6.23.0 (2026-11-04)

### 变更

- **命名规则统一**：图片目录恒为 `JM<ID>-P<章节序号:03>-<标题>/`，单章节也是 `P001`；`_dir_rule` 去掉按章节数的分支，少一段逻辑、少一种目录形态
- PDF 与 `info.json` 仍在 `JM <ID>/` 根；单章节旧目录 `JM<ID>-<标题>/` 会在重新下载时被清理

### 说明

- 文件名可以使用空格：jmcomic 的 `fix_windir_name` 只替换 `\t \n \r " * / : < > ? \ |`，空格保留；实测目录与 PDF 名 `JM350234-P001-董卓 上+下` 原样落盘

## v6.22.1 (2026-11-04)

### 变更

- 多章节目录序号前加 `P`：`JM<ID>-P<序号:03>-<标题>`（如 `JM350234-P001-董卓 上+下`）；单章节仍是 `JM<ID>-<标题>`

## v6.22.0 (2026-11-04)

### 变更

- **目录结构按单/多章节区分**：单章节图片放 `JM<ID>-<标题>/`；多章节每章一个 `JM<ID>-<序号:03>-<标题>/`（标题取本子含中文的 oname）；PDF 与 `info.json` 在 `JM <ID>/` 根
- 目录由 jmcomic 的 `DirRule` 动态生成（运行时传入规则），文件名恢复为原始 `00001.webp` 等，不再加 `P001-` 前缀
- 下载成功后清理旧扁平图片（根下 `00001.webp` / `P001-*`）与非本次的旧图片目录

### 说明

- 实测单章节 `JM 1200169`：`JM1200169-贝蒂喜欢恶作剧！！/00001.webp`…`00026.webp` + 根 PDF；多章节 `JM 350234`：`JM350234-001-董卓 上+下/`、`JM350234-002-董卓 上+下/` 各 25 张 + 根 PDF

## v6.21.0 (2026-11-04)

### 变更

- **图片直接放在 `JM <ID>` 目录**：不再创建 `JM<ID>-<标题>` 内层目录；`dir_rule.base_dir` 运行时指向漫画根，图片由 jmcomic 的规则直接落盘
- **文件名加章节序号前缀**：`P{章节序号:03}-{原文件名}`（如 `P001-00001.webp`），扁平目录下多章节不再互相覆盖；PDF 名仍为 `JM<ID>-<标题>.pdf`
- 下载成功后清理旧内层图片目录（`JM<ID>-<标题>` 及其章节子目录），旧缓存命中路径不受影响

### 说明

- 实测单章节 `JM 1200169` 为 26 张 `P001-*`；多章节 `JM 350234` 为 50 张（`P001-*` 与 `P002-*`），PDF 50 页

## v6.20.0 (2026-11-04)

### 变更

- **目录规则改回库根规则 `Bd`**：图片直接放当前漫画的图片目录，不再按章节建 `JP{序号}-{章节ID}` 子目录；旧 option.yml 的 `Bd/JP{Pindex:03}-{Pid}` 在加载时自动迁移为 `Bd`，重新下载时清理旧章节目录
- **取消「客户端域名」配置项**（`jm_client_domain`）；需要时仍可在 option.yml 手工加 `client.domain`，表单不会再覆盖它

### 说明

- 扁平结构的固有限制：多章节本子的各章图片同名（`00001.webp`…）会互相覆盖。实测 `JM 350234` 双章节：manifest 记录 50 张、磁盘实际 25 张、PDF 6.92MB（内容重复）。单章节本子不受影响

## v6.19.1 (2026-11-03)

### 修复

- **目录繁简转换未作用到图片目录与 PDF 名**：`dir_rule.normalize_zh` 只影响库自己生成的规则层级，而图片目录名 `JM<ID>-<标题>` 由模块拼接。`AlbumPaths.display_title` 现在对标题应用 `JmcomicText.to_zh`，`JMService.bind_config/set_download_root` 同步该设置；切换 `zh-cn`/`zh-tw` 后重下会生成对应繁简的目录与 PDF 名

## v6.19.0 (2026-11-03)

### 功能

- 新增「目录繁简转换」（`dir_rule.normalize_zh`）：默认 `zh-cn`（简体），可改 `zh-tw` 或留空不转换；依赖新增 `zhconv`，缺库时插件初始化补装
- 新增「客户端域名」（`client.domain`）：按 `api: a.com, b.com; html: c.com` 格式填写（支持全角冒号、换行/分号分隔），留空使用库内置域名

### 变更

- `option.default.yml` 与默认值同步加入 `normalize_zh: zh-cn`

## v6.18.3 (2026-11-03)

### 修复

- **jmcomic 日志经 AstrBot 日志链路丢失**：实测 `log: true` 时库 logger 的 `FLAG`、`propagate`、`level` 都正确，但记录没有进入 `astrbot.log`（root 传播在运行环境下不可靠）。改为给 `jmcomic` logger 挂一个桥接 handler，把记录转发到插件的模块 logger，日志稳定写入 AstrBot 日志（带 `[jmcomic]` 前缀）

## v6.18.2 (2026-11-03)

### 修复

- **开启「输出下载日志」后日志仍不出现**：`load_option` 在 `log: true` 时同时设置 `jmcomic` logger 的 `disabled = False`、级别 INFO、传播 True，并记录一行「jmcomic 下载日志已开启」及开关状态，便于确认是否生效

## v6.18.1 (2026-11-03)

### 修复

- **开启「输出下载日志」后日志仍不出现**：`log: true` 时除恢复 `FLAG_ENABLE_JM_LOG`，还把 `jmcomic` logger 的级别设为 INFO、传播恢复为 True；库的 `download_progress` 插件会关闭传播，关闭后记录只进它自己的 handler，AstrBot 日志收不到

## v6.18.0 (2026-11-03)

### 功能

- **下载参数独立成页**：option.yml 的全部字段集中到 Views「JM 下载 → 下载参数」页；原「下载」页删除，`jm_max_concurrent` 移到「发送与文件」
- 新增「下载路径」：相对 AstrBot 数据根的目录（默认保持旧位置 `plugin_data/astrbot_plugin_resource_query/JMDownload`）；填绝对路径且在数据根内时自动转相对，越界或含 `..` 回退默认，切换后重建下载目录与缓存
- 新增「输出下载日志」：默认开启 jmcomic 日志（`log: true`，写入 AstrBot 日志）；运行中从关闭改为开启时会恢复库的日志开关（库只有 `disable_jm_log`，没有 enable）

### 变更

- `option.yml` 的 `dir_rule.base_dir` 改为相对数据根保存；运行时解析为绝对路径，并按漫画图片目录覆盖
- 旧文件里的绝对 `base_dir` 在加载时自动转成相对写法

## v6.17.0 (2026-11-03)

### 功能

- **JM 下载参数全部改为 Views 可视化编辑**：图片/章节并发、下载缓存、还原混淆图、图片后缀、客户端类型、重试、超时、代理、Cookie 直接编辑 `config/jm/option.yml` 对应键，不再需要手改配置文件；`config.json` 不再保存下载参数
- 新增 `Scripts/gen_option.py`：按 `modules/jm/option_default.py` 生成默认 option.yml（默认写 `modules/jm/option.default.yml`，支持 `--stdout` 与 `--base-dir`）
- 删除「下载参数文件」配置项，option.yml 固定放在 `config/jm/`（与 `config.json` 同目录）

### 变更

- 「恢复默认」同时重置 `config.json` 与 `option.yml`
- 6.16.x 位于插件数据根的 `option.yml` 在加载时迁移到 `config/jm/`（新位置已存在则删除旧文件）

### 修复

- 旧版存在 `config.json` 的下载参数在首次加载时自动迁移到 `option.yml` 并清理旧键，用户已设置的值不丢

## v6.16.1 (2026-11-03)

### 修复

- **依赖版本校验取同名发行包的最高版本**：`pip --target --upgrade` 会残留旧 `dist-info`（本机把 2.7.5 升到 2.7.10 时实测），只看第一个 dist-info 可能读到旧版本，导致补装成功仍判冲突、每次启动都重装。改为用 `importlib.metadata.distributions()` 取最高版本比较

## v6.16.0 (2026-11-03)

### 重构

- **JM 下载参数改用 jmcomic 原生 option.yml**：首次加载在插件数据目录生成 `option.yml`，表单的并发、超时、重试、代理、Cookie 写入对应键；保存表单只覆盖这些键，手工添加的 `client.impl`、`client.domain`、`plugins` 等配置会保留。新增「下载参数文件」配置，填自定义路径时模块只读该文件、不再生成或覆盖
- 删除与 jmcomic 2.7.10 重复的代码：无 manifest 的旧版兜底收集（`_collect_images`）、下载器子类里的 `_save_raw` 转码覆写（6.15.0 起不再设 `download.image.suffix`，该分支已不可达）
- 下载结果统一从 `DownloadResult.manifest.image_filepath_list` 取图，详情与下载共用 option 文件

### 变更

- `requirements.txt` 将 `jmcomic` 从 `>=2.7.0,<3` 收紧为 `==2.7.10`：原来的下限约束配合 pip 的 `only-if-needed` 会一直停在首次安装的 2.7.5
- **依赖检查新增版本校验**：`requirements.txt` 里 `==` 锁定的版本与已装版本不一致时，插件初始化也会补装一次（之前只在缺库时补装）；`jmcomic` 2.7.5 → 2.7.10 无需手动重装
- 下载参数文件缺失时返回「option 配置文件不存在：<路径>」的可读错误

### 文档

- README 补 JM 目录结构、`option.yml` 字段说明与依赖锁定说明；修正「下载阶段直接转 JPEG」的过期描述（6.15.0 起保留站点原图）

## v6.15.1 (2026-11-03)

### 文档

- 画质提示改为实测值：同一 26 页 webp 本子 50→7.4MB、75→10.4MB、90→15.4MB，并注明不同本子差异较大

## v6.15.0 (2026-11-03)

### 功能

- **下载保留站点原图存档**：下载阶段不再把图片转成 JPEG，站点原图（多为 webp）按原格式保留在图片目录；PDF 生成时才按画质把非 JPEG 转码到临时目录，原图始终不被改写。存档与 PDF 一次下载完成，不需要下载两份

### 变更

- `jm_jpeg_quality`：默认 75 时 JPEG 原图直接嵌入、webp 转 JPEG，其它值统一按目标质量转码；画质提示同步说明「原图始终保留在图片目录」

## v6.14.1 (2026-11-03)

### 修复

- **总页数未知时进度不再误报 100%**：jmcomic 2.7.5 的 API 不返回总页数，旧写法在章节开始时逐章累加总数，多章节尚未全部开始时可能先到 100%；现在总数未知只报「已下载 N 张」，总页数已知（缓存记录或 2.7.10+ 接口）才显示百分比

## v6.14.0 (2026-11-03)

### 重构

- **按 jmcomic 2.7.x 源码重写 JM 下载链路**：用 `DownloadResult.manifest.image_filepath_list` 取按章节/页码排好序的图片，不再自己收集并按文件名排序；`check_exception=True` 让库直接抛 `PartialDownloadFailedException`，去掉手写失败数量判断
- 图片目录改为按章节分子目录（`JP{序号}-{章节ID}`），修复多章节漫画各章图片都叫 `00001.jpg`、平铺时互相覆盖导致 PDF 缺章的问题；旧版扁平图片在重新下载成功后自动清理
- 漫画详情改用轻量异步客户端（`new_jm_async_client` + `setup/close`），不再为查详情构造完整下载器
- 缓存层收敛：`info.json` 同时记录最近一次 PDF 文件名与大小，命中时直接判定、不再递归遍历图片目录；`check_local` 去掉无人使用的图片统计分支

### 优化

- **PDF 生成提速**：JPEG 转码改为线程池并行（最多 8 线程），`img2pdf` 用 `outputstream` 直接写盘；实测 40 张 webp 转码 1.45s → 0.28s
- **默认画质 75 走零二次转码路径**：下载阶段 jmcomic 直接落 JPEG，PDF 直接嵌入；其它画质仍下载原图后按目标质量转码
- PDF 先写同目录临时文件再原子替换，生成失败保留旧 PDF；旧命名 PDF 在成功后清理
- 代理地址未写协议时自动补 `http://`；Cookie 支持换行分隔与 `Cookie:` 前缀
- 缓存命中不再请求站点，PDF 存在时用 `info.json` 或 PDF 文件名恢复标题，离线也能秒回
- 旧版下载目录迁移改到线程中执行，避免首次 `/jm` 阻塞事件循环

### 修复

- **QQ 官方机器人下进度消息全部发送失败**：进度改为 `event.send(MessageChain().message(...))`，不再调用并不存在的 `event.message_result()`；按 10% / 2 秒节流，发送失败后本任务不再重试
- 页面信息页数缺失时显示「未知」而不是 `0`

## v6.13.0 (2026-11-03)

### 功能

- **依赖检查与补装上移到插件初始化**：`ModuleBase` 新增 `required_packages`（导入名 → 安装名），插件 `initialize()` 汇总所有已启用模块的声明，缺库时用 AstrBot 的 `pip_installer` 按插件 `requirements.txt` 补装一次；以后新增模块只需声明自己的依赖
- jm 模块不再在指令期补装：`/jm` 只复查，仍缺才按「缺少运行依赖」模板提示

### 重构

- `modules/jm/deps.py` 合并进新的 `core/dependencies.py`：探测缓存、缺失列表、安装包装都由插件层统一提供
- 删除「正在补装依赖」模板（补装已不在指令期发生，模板回到 11 条）

## v6.12.0 (2026-11-03)

### 功能

- **缺库时自动补装**：`/jm` 前若 `jmcomic` / `img2pdf` / `Pillow` 缺失，先按「正在补装依赖」模板提示，再用 AstrBot 自带的 `pip_installer` 按插件 `requirements.txt` 补装一次；装好后继续本次下载（含传递依赖），仍失败才发「缺少运行依赖」模板
- 同一个模块内用锁串行补装，避免并发请求重复 pip

### 说明

- AstrBot 只在「安装插件 / 它自己的插件更新 / 失败插件恢复 / 插件导入抛 `ModuleNotFoundError`」时自动装依赖；普通重载与插件自更新（`/query update`）都不触发。jm 的重依赖又是延迟导入，绕开了导入失败的恢复路径，因此缺库时需要插件自己补装。

## v6.11.0 (2026-11-03)

### 功能

- **运行依赖检测**：插件加载与每次 `/jm` 前检测 `jmcomic` / `img2pdf` / `Pillow`；缺库时不再把 `ModuleNotFoundError` 抛给聊天，改为按「缺少运行依赖」模板提示（可在 Views 修改），并把缺失的导入名与安装名写入日志
- 依赖检查用 `importlib.util.find_spec`，不触发重依赖初始化；服务层下载前也复查，其他调用方同样受益

### 修复

- **缺库会导致插件加载失败/报错**：`pdf.py` 在模块顶层 `from PIL import Image`，依赖缺失时导入插件即失败；改为在 `make_pdf()` 内导入，缺库只影响 JM 下载并返回可读原因

## v6.10.0 (2026-11-02)

### 功能

- **JM 消息模板化**：下载流程的漫画信息、开始下载、使用本地缓存、下载进度（总数已知 / 未知）、下载完成、失败、超过大小上限、发送失败、未生成 PDF 共 10 条消息改为 Views 可配置模板，每个模板只能使用该阶段已产生的变量，保存时后端校验
- JM 配置页按「下载 / 发送与文件 / 消息模板」分组，并新增变量配置页（中文说明与示例值）

### 修复

- **`/jm` 指令崩溃**：`JMModule` 读取了不存在的 `JMService.config` 属性，任何下载都会抛 `AttributeError`；现由服务提供只读 `config` 属性
- 群聊、用法与无效 ID 提示保持代码内文案（属指令说明，不随模板变化）

### 重构

- JM 服务不再拼接用户文案：进度回调只报已下载数 / 总数，失败原因放在 `DownloadResult.error`，由模块按模板渲染；删除模块与服务的重复整数解析
- 模板渲染、整数解析与模板变量提取抽到 `common/utils.py`，`ModuleBase` 统一实现模板变量校验，更新模块改用共享实现
- PDF 合成跳过坏图时记录原因与数量，不再静默忽略

## v6.9.0 (2026-11-02)

### 重构

- **提交号变量改名**：`{sha}` / `{sha7}` → `{latest_sha}` / `{latest_sha7}`，明确表示它们属于远端版本
- 插件加载时自动把用户已保存模板中的旧变量替换为新名；仍含旧变量的模板在保存时会被校验拒绝

## v6.8.0 (2026-11-02)

### 功能

- **按流程限制模板变量**：检查中只能用 `{current}`；检测结果用 `{current}` `{latest}` `{sha}` `{sha7}`；完成消息用 `{current}` `{sha}` `{sha7}`；失败消息用 `{current}` `{error}`
- Views 只提供对应变量标签；保存时后端校验，模板含不可用变量会拒绝并提示可用变量（基类新增 `validate_config_payload()` 钩子）

### 重构

- `variables` 完全按阶段赋值：初始为空，`current` 在发送检查中提示前写入；未赋值的变量由 `_render` 保留占位符

## v6.7.1 (2026-11-02)

### 重构

- **精简模板变量初始化**：`variables` 只赋当前已知值（启动时仅 `current`），未赋值的变量由 `_render` 原样保留 `{name}` 占位符，不再预填空字符串

## v6.7.0 (2026-11-02)

### 功能

- **定时更新成功后发送消息**：新增配置「定时更新通知会话」（`notify_session`，填 `unified_msg_origin`）；留空时回退到最近一次 `/query update` 的会话，两者都没有则只写日志
- 定时任务的开始/结束、检查结果、跳过/成功/失败均写入 AstrBot 日志（含下载字节数、重载结果）

### 说明

- 定时成功消息使用「更新完成消息」模板渲染；发送失败只记日志，不影响更新结果

## v6.6.1 (2026-11-02)

### 修复

- **日志重复**：插件每次重载都会重新定义转发处理器类，`isinstance` 判定失效，旧处理器越积越多（实测 3–4 份）；改为按类名清理旧转发处理器与旧文件处理器，再挂唯一的新处理器

## v6.6.0 (2026-11-02)

### 重构

- **只保留 AstrBot 统一日志**：移除自建 `plugin_data/<插件>/logs/<模块>.log` 与文件写入；模块日志只进入 `data/logs/astrbot.log` 与 WebUI 实时日志（带 `[astrbot_plugin_resource_query]` 标记）
- 分割线不再插入前后空行，保持 AstrBot 日志格式整齐

## v6.5.1 (2026-11-01)

### 修复

- **日志转发导致插件重载失败**：子 logger 记录直接传播到 AstrBot 插件 logger 时，父级过滤器不执行，缺 `plugin_tag` 触发 `ValueError`；改为克隆记录并显式交给插件 logger 处理，同时关闭子 logger 向上传播避免重复

## v6.5.0 (2026-11-01)

### 功能

- **日志双写**：模块日志同时写入 AstrBot 统一日志（`astrbot.plugin.<插件>.modules.<模块>`，WebUI 实时日志可见）与自建 `plugin_data/<插件>/logs/<模块>.log`（追加、不轮转）
- **自建日志可读性**：每次加载/运行前后留空行 + 分割线；更新流程文案改为中文（检查结果、下载字节数、替换、重载、失败原因等）
- 所有模块与 core 的 logger 统一走 `module_logger()`，AstrBot 侧按插件 logger 归属；`logs/<模块>.log` 仍保留

## v6.4.2 (2026-11-01)

### 修复

- **`message_done` 的 `{current}` 显示更新前版本**：更新成功后重读插件目录的 `metadata.yaml`，`{current}` 现在表示本地已更新到的版本；`{latest}` 仍是远端仓库版本

## v6.4.1 (2026-11-01)

### 修复

- **模块日志挂错命名空间**：AstrBot 以 `data.plugins.<插件名>` 导入插件，处理器此前按 `astrbot_plugin_resource_query` 前缀挂载，导致只有分割线、模块内的记录没写入；改为按运行时实际包名挂载
- 分割线的来源行号改指向调用方（`stacklevel=2`）

## v6.4.0 (2026-11-01)

### 功能

- **模块日志系统**：每个模块一份 `plugin_data/<插件>/logs/<模块>.log`，追加写入；格式复用 AstrBot（`[YYYY-MM-DD HH:MM:SS.mmm] [Plugin] [级别] [模块:行号]: 内容`），每行带时间戳，插件加载与每次更新运行用分割线隔开
- 更新流程记录解析提交、下载（代理/直连、字节数）、替换、重载等细节；移除旧「每次运行一个文件、保留 10 个」的日志机制

### 重构

- **默认值同步**：用户配置回填到 `config.py`（update 的检查/检测/完成模板、jm 默认不发送文件、mimo / wasu 变量说明）
- **移除 `elapsed` 变量**：模板、变量说明与代码都不再提供耗时

## v6.3.0 (2026-11-01)

### 重构

- **指令总是强制更新**：`/query update` 不再比较版本号（移除 `-F` 参数与配置「强制更新」）；定时更新仍只比较版本号
- **消息流程简化**：收到指令立即发「检查中提示」→ 检查完成发「检测结果」（当前版本 → 最新版本 + commit）→ 结束后发「更新完成消息」或「失败消息」
- **模板精简为 4 条**：`message_checking` / `message_found`（检测结果）/ `message_done` / `message_error`；删除 `message_skip` 与 `message_reload_failed`，自动重载失败统一走失败消息
- `message_done` 改用 `{latest}`（更新后的版本）与 `{sha7}`（远端提交）；定时触发不生成、也不发送任何消息

## v6.2.0 (2026-11-01)

### 功能

- **新增「重载失败提示」模板**：`message_reload_failed`，可在 Views 消息模板页编辑（变量 `{current}` `{error}`）；自动重载失败时聊天显示该模板，重载成功仍显示「更新完成消息」
- 重载结果同时写入更新日志（`reload=ok` / `reload=failed error=...`）

## v6.1.3 (2026-11-01)

### 修复

- **重载结果改为状态写日志**：`reload_plugin` 返回 `{"ok", "error"}`，不再拼接「√ 插件已自动重载，新版本已生效」「请手动在 WebUI 重载插件」等用户文案；更新日志只写 `reload=ok` / `reload=failed error=...`
- **日志去掉与模板重复的中文**：`result=skip（已是最新）` → `result=skip`，`reload=发起中` → `reload=start`

## v6.1.2 (2026-11-01)

### 修复

- **更新消息不再由代码拼兜底文案**：检查失败、安装失败与异常统一渲染配置的 `message_error`，`{error}` 只放原始错误详情；删除 `× 更新异常`、`更新失败`、「没有可用的下载地址」等代码内文案
- **配置读取去掉重复默认值**：`force_update` / `schedule_enabled` / `max_retries` 不在代码里写死兜底，缺省值只来自 `config.py`
- `do_update` 返回值由 `message` 改为 `error`（只带失败原因，不生成用户文案）

## v6.1.1 (2026-11-01)

### 修复

- **代理候选只来自配置**：`_proxy_candidates` 不再内置 `https://gh-proxy.com/` 兜底，改为「配置的代理 → 直连」；配置留空即直连。`config.py` 的默认代理值仍为 `https://gh-proxy.com/`，提示同步改为「留空则直连」

## v6.1.0 (2026-11-01)

### 功能

- **`/query update -F` 强制更新**：加 `-F`（大小写均可）忽略版本号直接重装；配置「强制更新」开启时无需加参数也强制更新
- **定时更新只比较版本号**：有新版本才更新，不使用强制
- **移除本地提交号**：不再读写 `.git`，模板变量只保留远端 `{sha}` / `{sha7}`，默认模板的 commit 行改为远端提交

### 重构

- **更新统一改用源码归档 zip**：删除 git 克隆与回退分支，下载 `archive/<commit>.zip` 后整目录替换；临时目录仍在 `plugin_data/<插件>/tmp/update` 并清理

## v6.0.3 (2026-11-01)

### 功能

- **更新改为 git 克隆优先**：`do_update` 先用 `git` 浅克隆指定提交到 `plugin_data/<插件>/tmp/update`，再整目录替换插件目录（含 `.git`），更新后 HEAD 与源码一致，提交号可读、可按提交判断更新；`git` 不可用或克隆失败时回退 zip，并整目录清空重装（不保留旧 `.git`，避免 HEAD 落后导致反复更新）
- 代理候选同样用于 git 克隆 URL（`<代理前缀><仓库地址>`），直连兜底

### 修复

- **Windows 只读文件清理**：新增 `_remove_tree`，删除失败时先去掉只读属性，避免 git 对象或临时目录残留

### 重构

- 移除 `_EXCLUDE` 白名单与 `shutil.copytree` 增量覆盖，统一走「整目录替换」

## v6.0.2 (2026-11-01)

### 功能

- **当前提交从插件目录读取**：插件是 git 仓库（`.git` 存在）时读取 `HEAD`，更新判断在版本相同的情况下再比较远端提交号；恢复 `{current_sha}` / `{current_sha7}` 变量与默认模板的 commit 行。无 `.git` 时只比较版本号，不会反复重装

### 修复

- **更新后旧文件残留**：`do_update` 的保留白名单此前包含 `.github` / `__pycache__` / `.gitignore` / `tests`，重装后这些旧文件不会被删除；现只保留 `.git`

### 重构

- **临时解压目录移入 plugin_data**：由插件目录旁的 `<插件>_tmp_update` 改为 `plugin_data/<插件>/tmp/update`，并用 `try/finally` 保证成功或失败都清理

## v6.0.1 (2026-11-01)

### 重构

- **`defaults.py` 改名 `config.py`**：各模块的模块设置字段、分组、账号表单字段、默认模板、变量说明与示例统一放在 `modules/<模块>/config.py`；模块只保留类属性（`config_fields` / `config_groups` / `account_fields` / `account_groups` / `variable_defaults` / `var_samples` / `default_template`），不再逐个覆写方法
  - update 的「每个模板可用变量」并入 `CONFIG_FIELDS` 的 `variables` 字段，删除模块里的 `get_config_fields` 覆写
  - mimo / wasu 的账号字段与分组从 `module.py` 移入 `config.py`；mimo 设备字段默认值改为字段内直接声明
- **移除更新状态文件**：不再读写 `update_state.yaml` / `update_state.json`；当前版本直接读插件目录的 `metadata.yaml`，自动更新只比较版本号（远端提交号仅用于下载与日志）。`{current_sha}` / `{current_sha7}` 变量与默认模板里的 commit 行一并移除

## v6.0.0 (2026-11-01)

### 重构

- **配置改为 Python 默认值 + JSON 用户配置**：
  - 默认值、字段定义（label/type/hint）、默认模板与变量说明移入各模块的 `defaults.py`，删除 `modules/<模块>/config.yaml`
  - 用户配置改为 `plugin_data/.../config/<模块>/config.json`，只保存值（扁平键值 + `variables` 段），缺少的项回退 Python 默认值
  - 保存只写模块声明的字段，只读字段（如 `current_version`）不会落盘；恢复默认移除值键、保留变量配置
- **旧配置自动迁移**：首次读取时把 `config.yaml`（块结构 / 扁平结构 / jm 的 `defaults`+`fields` 旧结构）与 `var_config.json` 转成 `config.json` 并删除原文件；`update_state.yaml` 迁移为 `update_state.json`
- **JM 设置页恢复**：jm 的 12 项下载配置此前因默认配置结构不被识别而无法在 Views 中编辑，现已随 `defaults.py` 正常显示

### 移除

- `modules/{mimo,wasu,jm,update}/config.yaml`
- `common/yaml_utils.py` 的写入与缓存能力，仅保留旧配置迁移所需的 `parse_yaml`

### 其他

- YAML 解析器改为按需导入，只在迁移旧文件时加载；带引号的值按字符串保留（如 `"177.40"` 不再变成 `177.4`）

## v5.9.26 (2026-10-31)

### 修复

- **单条消息模板恢复默认无效**：`onClick` 里有两个同名 `case 'reset-template'`（账号模板的旧分支在前），消息模板按钮实际走进了旧分支；账号模板按钮改为 `reset-account-template`

### 重构

- **用户配置成为唯一来源**：`ConfigStore` 首次把 `modules/<模块>/config.yaml` 复制到 `plugin_data/.../config/<模块>/config.yaml`，之后字段定义、默认值、变量都从用户配置读取；Views 的 schema 也动态来自用户配置
- **配置迁移**：旧版本用户配置（只有值、缺字段定义）在读取时补全 label/type/hint；旧 `config.json` 与 `var_config.json` 自动迁移
- **变量并入用户配置**：变量保存在 `config/<模块>/config.yaml` 的 `variables` 段，不再使用 `var_config.json`

---

## v5.9.25 (2026-10-31)

### 功能

- **配置只从用户目录加载**：`ConfigStore` 优先读 `plugin_data/<插件>/config/<模块>/config.yaml`；不存在时把 `modules/<模块>/config.yaml` 的默认值复制过去，之后不再合并默认；旧 JSON 迁移时用默认值补全
- **模块设置恢复默认**：新增 `config/reset` 接口与「恢复默认」按钮，恢复后重排定时任务
- **消息模板恢复默认**：单条模板带「↺ 恢复默认」，整组带「全部恢复默认」（填入默认值，保存后生效）
- **变量可新建 / 删除**：变量配置页新增「＋ 添加变量」，删除已有行；保存写入 `var_config.json`

---

## v5.9.24 (2026-10-31)

### 功能

- **变量配置页**：update 变量页改名为「变量配置」并恢复可编辑（名称 / 说明 / 示例值 / 显示）；保存后模板标签与预览随之刷新，预览优先使用用户填写的示例值
- **按消息过滤变量标签**：每条模板只列出实际可用的变量（检查中 / 发现新版本：版本 + 两组提交号；完成：再加耗时；已是最新：版本 + 提交号；失败：当前版本 + 错误）
- **提交号区分当前与远端**：新增 `{current_sha}` / `{current_sha7}`（本地已更新到的提交）与 `{sha}` / `{sha7}`（远端提交），变量页与预览同步
- **默认消息模板同步**：把用户自定义的 5 条模板写入 `modules/update/config.yaml` 的默认值

---

## v5.9.23 (2026-10-31)

### 修复

- **消息模板变量未替换**：`_render` 之前遇到缺失变量会整条放弃替换（例如「检查中提示」里写了 `{sha}` 但该阶段未传入），现在始终传入完整变量字典（未产生值的阶段为空字符串），缺失变量保留 `{name}` 占位符，其余照常替换
- **「检查中提示」改为检查完成后发送**：这样 `{latest}` `{sha}` `{sha7}` 在这一条里也有值；`check_update` 现在总是获取远端提交号，并传给下载复用，不增加请求数

### 界面

- **变量说明页**：update 恢复「变量说明」页（只读：变量名 / 说明 / 示例值）
- **变量标签显示中文名**：按钮文字改为「当前版本」「短提交号」等，`{name}` 放在悬停提示
- **模板编辑框降高**：左右对比的编辑与预览框最小高度由 220px 降到 88px

---

## v5.9.22 (2026-10-31)

### 功能

- **消息模板左右对比**：update 的 5 个消息模板改为 `template` 字段类型，左侧编辑、右侧实时预览（变量用示例值替换）；下方变量标签点击插入到光标处
- **变量示例值**：基类新增 `get_var_samples()`（写入 schema 的 `variable_samples`），update 为 `{current}` `{latest}` `{sha}` `{sha7}` `{elapsed}` `{error}` 提供示例值供预览
- 「模板变量」页不再出现（`variables_editable=false`），变量通过模板页的标签与预览使用

---

## v5.9.21 (2026-10-31)

### 修复

- **消息模板独立成页**：配置字段支持 `group`，模块可声明 `config_groups`；update 的 5 个 `message_*` 归入「消息模板」页，网络 / 强制更新 / 自动更新留在「模块设置」
- 移除「模板变量」页：变量说明改为「消息模板」页顶部的提示（变量由代码决定，不可编辑）

---

## v5.9.20 (2026-10-31)

### 修复

- **模板变量只读展示**：update 的变量由代码决定，新增 `variables_editable`（默认 true，update 为 false）；Views 对只读模块隐藏「保存变量」与编辑列，仅展示变量名与说明
- **「模块设置」提到第一页**：模块页签顺序改为 模块设置 → 账号管理 → 模板变量

---

## v5.9.19 (2026-10-31)

### 功能

- **配置结构合并**：`config.yaml` 从 `defaults` + `fields` 两段改为每项一个块（`value` + `label/type/hint`），默认值与字段定义写在一起；jm 等旧结构继续兼容
- **用户配置同构**：Views 保存的 `config/<模块>/config.yaml` 也按块结构写（每项只有 `value`），与默认配置键一致；旧扁平格式与 `config.json` 自动兼容迁移
- **强制更新开关**：新增 `force_update`（默认开），控制手动 `/query update` 是否忽略版本判断；自动更新始终按版本/提交判断
- **自动更新判断**：优先比较 `metadata.yaml` 版本号，版本相同再比较提交号；本地已更新到的提交记录在 `plugin_data/<插件>/update_state.yaml`，更新成功后写入；版本与提交都相同则跳过
- **模板变量页**：update 模块声明 `get_var_definitions()`，Views 出现「模板变量」页，列出 `{current}` `{latest}` `{sha}` `{sha7}` `{elapsed}` `{error}`

---

## v5.9.18 (2026-10-31)

### 修复

- **旧 JSON 配置在插件加载时迁移**：此前只有读取过模块配置才会迁移，jm 的 `config.json` 在未使用该模块时不会被转换；现在基类 `on_load` 会读取一次配置，插件加载即完成迁移

---

## v5.9.17 (2026-10-31)

### 修复

- **完成消息重复发送**：结果消息既通过 `notify` 发出、又由指令 `yield` 了一次；改为过程提示走 `notify`，结果只由指令返回

---

## v5.9.16 (2026-10-31)

### 修复

- **聊天进度消息发送失败**：`event.message_result()` 在 WebChat 事件上不存在（`'WebChatMessageEvent' object has no attribute 'message_result'`），改用 `MessageChain().message(text)` 经 `event.send` 发送

---

## v5.9.15 (2026-10-31)

### 功能

- **用户配置改为 YAML**：Views 保存的模块配置由 `config/<模块>/config.json` 改为 `config/<模块>/config.yaml`（用户配置）；`modules/<模块>/config.yaml` 为默认配置；旧 JSON 在首次读取时自动迁移为 YAML 并删除
- **消息模板**：更新的检查中、发现新版本、完成、已是最新、失败五条消息均可配置（`message_*`），支持 `{current}` `{latest}` `{sha}` `{sha7}` `{elapsed}` `{error}` 变量
- **配置页支持多行输入**：Views 新增 `textarea` 字段类型，消息模板用多行编辑
- `do_update` 返回结构化结果 `{ok, sha, message}`，消息渲染不再依赖字符串里的对勾判断

---

## v5.9.14 (2026-10-31)

### 功能

- **定时更新**：新增 `schedule_enabled`（默认开启）与 `schedule_cron`（默认 `0 4 * * *`）配置；插件加载时通过 AstrBot 的 `cron_manager` 注册 basic job，重载/卸载时清理同名任务
- **定时更新行为**：只在远端版本不同时才下载重装；与手动 `/query update`（总是重装同步）共用同一执行体，靠 `force` 参数区分
- **运行日志**：每次执行写 `plugin_data/<插件>/logs/update/<时间戳>_<触发方式>.log`（触发方式为 `chat` 或 `schedule`），只保留最近 10 个
- 基类新增 `on_load` / `on_unload` 异步钩子，入口的 `initialize` / `terminate` 统一调用，供模块注册与清理外部资源

---

## v5.9.13 (2026-10-30)

### 重构

- **模块配置统一来自 YAML**：新增 `common/module_config.py`（`load_defaults` / `load_fields`）；`update` 与 `jm` 的默认值与字段定义改为读各自 `config.yaml`，删除 `update/module.py` 的 `_DEFAULT_CONFIG` / `_CONFIG_FIELDS` 与 `jm/utils.py` 的 `_FALLBACK_*`
- **保存过滤也以 YAML 为准**：`accept_config_payload` 按 `config.yaml` 声明的键过滤，`current_version` 等只读字段不会写回
- **mimo / wasu 去掉写死的兜底值**：默认模板、设备标识、User-Agent 全部以 `config.yaml` 为准
- 优先级保持：`config/<模块>/config.json`（网页保存）> `modules/<模块>/config.yaml`（插件默认）

---

## v5.9.12 (2026-10-30)

### 修复

- **脚本内联进入口 HTML**：实测当前 AstrBot 版本下，Views 入口的任何外部资源请求（`core.js`、`js/*`、`style.css`）都回落为入口 HTML（补斜杠、换路径结果相同），页面脚本实际不会加载；现把 1110 行脚本内联进 `index.html`，删除外部 `core.js`
- 影响：入口 HTML 由 17 KB 增至约 55 KB；后续若运行版本支持外部资源，可再拆出

---

## v5.9.11 (2026-10-30)

### 修复

- **回退 Views 前端多文件拆分**：AstrBot 4.29.3 的视图路由只服务入口 HTML，`js/base.js`、`style.css` 等相对资源请求全部回落为 `index.html`（实测返回 `text/html` 且内容与入口相同），导致脚本与样式都不加载；恢复 5.9.8 的单文件 `core.js` 与内联 CSS
- 结论：当前 AstrBot 版本下 Views 只能单文件入口，多文件拆分需等运行版本支持后再做

---

## v5.9.10 (2026-10-30)

### 修复

- **JM 模块初始化失败**：`get_astrbot_data_path()` 返回 `str`，构造 `JMService` 时缺少 `Path()` 包装，导致 `TypeError: unsupported operand type(s) for /: 'str' and 'str'`，插件加载后立即失败、`query update` 不可用；已补回包装

---

## v5.9.9 (2026-10-30)

### 重构

- **Views 前端拆分**：`views/template-editor/core.js`（1110 行）拆为 `js/base.js`（状态、工具、API 与加载）、`js/render.js`（导航与页面渲染）、`js/account.js`（账号模态框与增删改登录）、`js/template.js`（模板与变量）、`js/main.js`（刷新、事件与初始化）；内联样式抽为 `style.css`
- 脚本按 `index.html` 顺序加载并共享全局作用域，行为不变；拆分后各文件 126–344 行

---

## v5.9.8 (2026-10-30)

### 重构

- **基类拆出存储对象**：账号增删改移到 `core/accounts.py`（`AccountStore`），配置读写移到 `core/config_store.py`（`ConfigStore`）；`ModuleBase` 只保留模块契约与薄转发，由 468 行降到 301 行
- 对外接口不变：`get_accounts` / `save_accounts` / `delete_account` / `load_module_config` / `save_module_config` 保持原签名，子类覆盖行为不受影响

---

## v5.9.7 (2026-10-30)

### 样式

- **注释精简**：删除 185 处 `Args:` / `Returns:` / `Raises:` / `Yields:` / `Attributes:` 模板块与全部 `# ═══` 装饰分隔线，并清理 104 行孤立空注释；注释行由 1990 降到 629（占全部代码行 31.8% → 13.4%），保留「为什么」与兼容说明
- 同步更新工作区 `AGENTS.md` 代码规范与 `Guides/CODE_GUIDE.md`「文件头与注释」：注释只写「做什么 / 为什么」，不再要求复述签名

---

## v5.9.6 (2026-10-30)

### 重构

- **入口拆层**：全局 Views 接口移到 `core/web.py`（`GlobalWebApi`），指令参数解析与帮助文本移到 `core/commands.py`，`main.py` 只保留模块注册、接口注册与指令分发
- **删除 `PluginManager`**：直接使用 `ModuleRegistry`，去掉纯转发层；账号与页面描述的汇总并入 `GlobalWebApi`
- **统一查询结果模型**：`query()` 一律返回 `QueryResult` 子类，`render()` 直接调用 `to_text()`；去掉 `get_result_class` 与 dict 协议，`QueryResult` 不再强制抽象
- 指令参数解析容忍前导 `/`，避免唤醒前缀未被剥离的平台下无法识别指令

---

## v5.9.5 (2026-10-30)

### 重构

- **模块配置接口收进基类**：`config` 的 GET/POST 路由由 `ModuleBase` 统一提供，各模块只追加自有接口；更新模块通过 `config_payload` / `accept_config_payload` 钩子保留版本号展示与字段过滤
- **账号指令收进基类**：`ls` / `del` / 全量查询 / 单账号查询由基类实现，MiMo 与华数只声明账号称谓与列表项样式；OTP 仍由 MiMo 自行处理
- 删除 4 份重复的配置接口实现、2 份账号指令实现与 3 处账号查找逻辑，模块文件行数分别减少约 210 / 189 行

---

## v5.9.4 (2026-10-30)

### 重构

- **JM 模块改用异步下载**：改用 jmcomic 2.7 的 `download_album_async` 与 `JmAsyncDownloader`，下载在事件循环内完成，进度直连、不再需要线程池与跨线程转发
- **JM 模块拆分**：`core/manager.py` 与 `downloader.py` 拆为 `paths.py`（目录布局与旧数据迁移）、`cache.py`（`info.json` 与本地 PDF 判定）、`pdf.py`（流式压缩合成）、`service.py`（下载编排）、`models.py`；`module.py` 只保留指令语义与消息编排
- **PDF 生成改为流式**：逐张压缩到临时文件后再交给 img2pdf，内存占用从「全部页面字节」降到「单张」
- **旧目录迁移移出加载期**：改到首次使用 JM 指令时执行（幂等），插件加载不再产生磁盘副作用
- 关闭 jmcomic 自身日志，避免刷屏；异常提示改为按异常类名映射

---

## v5.9.3 (2026-10-30)

### 变更

- **更新模块默认代理改为 `https://gh-proxy.com/`**：`gh-proxy.cn` 已失效（503），从默认值与候选列表移除；用户配置的代理仍优先，失败回退默认镜像与直连
- **全项目禁用三引号注释**：35 个 Python 文件、341 处 `"""..."""` docstring 全部改为 `#` 注释（函数体仅剩说明时补 `pass`），并把该规则写入项目规范

---

## v5.9.2 (2026-10-30)

### 修复

- **恢复指令的 `/` 前缀**：5.9.1 按本机配置去掉了文档与帮助文本中的 `/`，但该配置只在本机生效，AstrBot 默认指令仍需 `/`；现恢复 `/query`、`/jm`、`/mimo`、`/wasu` 写法
- 本机测试可发无前缀命令（`jm 181251`、`query update`），但不要把该写法写进 README、帮助文本或其他对外文档

---

## v5.9.1 (2026-10-30)

### 修复

- **指令前缀可省略**：帮助文本、用法提示、配置说明与 README 中的 `/query`、`/jm`、`/mimo`、`/wasu` 去掉 `/`；按本机 AstrBot 配置，直接发命令名即可

---

## v5.9.0 (2026-10-30)

### 变更

- **插件页面迁移到 Views 机制**：管理界面目录由 `pages/` 改为 `views/`，适配 AstrBot 新版可视化视图（`pages/` 仅作兼容别名）
- 前端 bridge 改用 `window.AstrBotPluginView`，旧版 AstrBot 自动回退 `window.AstrBotPluginPage`
- 新增 `.astrbot-plugin/i18n/{zh-CN,en-US}.json`，为视图提供标题与描述
- 代码与配置注释中的「Pages」措辞统一改为「Views」

---

## v5.8.4 (2026-10-29)

### 修复

- **代理失效时自动回退**：`/query update` 先试用户配置的代理，失败后回退「直连 → gh-proxy.com → gh-proxy.cn」；此前配置了失效镜像（`gh-proxy.cn` 返回 503）会导致检查更新直接失败
- 更新模块默认代理改为空（留空 = 直连优先 + 镜像回退），已保存的旧值仍会被优先尝试

---

## v5.8.3 (2026-10-29)

### 修复

- **重载路由修正**：AstrBot 4.29.3 的 REST 路由实际是 `/api/v1/plugins/{name}/reload`；5.8.2 误写为 `/api/plugins/...`，会先吃一次 405 再回退旧路由
- **更新下载地址容错**：未配置代理时依次尝试「直连 → gh-proxy.com → gh-proxy.cn」，实测 gh-proxy.cn 返回 503，直连与 gh-proxy.com 可用；用户在更新配置里填了代理则只走该代理

---

## v5.8.2 (2026-10-29)

### 适配

- **适配 AstrBot 4.29.3**：`/query update` 的重载步骤优先调用新版 REST 路由 `/api/plugins/{name}/reload`，旧版 AstrBot 自动回退到 `/api/plugin/reload`
- 已在本机 AstrBot 4.29.3 实测：插件加载、Dashboard 重载、JM 旧数据迁移（25 个目录）均正常

---

## v5.8.1 (2026-10-29)

### 修复

- **收窄 JM 命名改动范围**：5.8.0 把图片目录与 PDF 也改成了 `JM <ID>-<标题>`；现按预期只改 `JMDownload` 第一层目录（`JM <ID>`），图片目录与 PDF 文件名恢复 `JM<ID>-<标题>`
- 消息提示恢复为 `JM<ID> 开始下载…` / `JM<ID> 使用本地缓存…`
- 迁移逻辑相应调整：只改第一层目录名，子项不再改名；5.8.0 期间已产生的 `JM <ID>-<标题>` 子目录仍可被识别，不会重复下载

---

## v5.8.0 (2026-10-29)

### 变更

- **JM 下载目录迁入插件数据目录**：`JMDownload/` 由 AstrBot 数据根目录移到 `plugin_data/astrbot_plugin_resource_query/` 下，插件重装不会带走已下载的漫画
- **漫画目录与文件命名加空格**：`JM181251` → `JM 181251`、`JM181251-标题` → `JM 181251-标题`，PDF 文件名同步；`/jm` 提示文本与 README 目录示例一并更新
- **旧数据自动迁移**：插件启动时把旧位置 `JMDownload/JM<ID>/` 下的漫画搬到新目录并改用新命名，目标已存在的漫画不覆盖；过渡版本 `ready/*.pdf` 归位到对应漫画目录
- `/jm` 指令现在也接受 `JM 181251` 这种带空格的输入

---

## v5.7.1 (2026-09-28)

### 优化

- **全项目代码风格统一**：使用 ruff 0.16.7 格式化，35 个 Python 文件全部符合格式规范
- 修复 ruff 可自动修复的问题：`__all__` 按字母序排列、import 块排序、移除未使用的 `Request` 导入、`Callable` 改从 `collections.abc` 导入
- 补齐部分文件末尾缺失的换行符

> 本次仅涉及代码风格与导入整理，**无任何功能或行为变化**（已用 AST 与字符串常量对比验证，内嵌的 Pages 界面 HTML/JS 未被改动）。
>
> 仍有 22 条 ruff 提示未处理，均需人工判断、不属于自动修复范围：19 条 `BLE001`（捕获裸 `Exception`，与 `CODE_GUIDE.md` 的自定义异常规范相关）、`S110` / `S112`（异常被静默忽略，建议记录日志）、`PERF102`（可用 `values()` 取字典值）。留待后续单独处理。

---

## v5.7.0 (2026-09-25)

### 变更

- **移除 JM 配置页的「启用下载功能」开关**：模块总开关统一由 AstrBot 原生配置 `modules.jm_enabled` 控制，关闭后模块不再加载，指令与配置页同时隐藏，重复的页内开关已无必要
- `/jm` 指令不再检查 `jm_enabled`，直接由模块是否加载决定可用性；历史配置文件中残留的 `jm_enabled` 字段会被忽略

---

## v5.6.0 (2026-09-22)

### 🎨 界面

- **全项目图标改为黑白单色**，不再使用彩色 Emoji：
  - 模块图标：MiMo `▤`、华数 `◎`、JM `⇩`、插件更新 `⇧`
  - 状态提示：`√` 成功、`×` 失败、`!` 警告；移除 🔍 等装饰符号
  - Pages 按钮：登录 / 测试 / 保存改为纯文字，密码切换按钮改为「显示 / 隐藏」
  - 插件 logo 由彩色转为黑白
- 对应调整密码输入框右侧留白，避免文字按钮覆盖输入内容

---

## v5.5.0 (2026-09-22)

### ✨ 变更

- JM 详情精简为三行，移除「页数」与「简介」：

  ```
  I  D：1436220
  标题：乡村妹妹与纯真的诱惑2
  作者：ミズノズク
  ```

- 详情的 ID 行改为把空格放在字母中间，使全角冒号与「标题」「作者」对齐
- 消息中的漫画标题不再截断，完整显示（仍优先使用含中文的简短名）

---

## v5.4.1 (2026-09-22)

### 🐛 修复

- **无效缓存的漫画信息不再复用**：`info.json` 中名称为「未知」或获取失败的历史记录会被忽略并重新获取，修复详情一直显示「标题：未知」的问题
- **命名变更后的残留目录**：图片只从当前使用的 `JM<ID>-<标题>` 目录收集，并在下载完成后清理其它同前缀的旧目录，避免同一部漫画重复占用磁盘或 PDF 出现重复页

### ⚡ 变更

- 并发默认值调整：漫画级 `2`、章节级 `2`、图片级 `10`

---

## v5.4.0 (2026-09-22)

### ✨ 变更

- **JM 详情改为固定五行格式**（字段对齐，缺失值用占位符补齐）：

  ```
  ID  ：1210143
  标题：贝蒂喜欢恶作剧2
  作者：KINN
  页数：26
  简介：空
  ```

  作者缺失显示「未知」，页数缺失显示「未知」，简介为空显示「空」

- **新增「详情在下载完成后发送」开关**：
  - 关闭（默认）：下载前发送；首次下载时接口不提供页数，该行显示「未知」
  - 开启：下载完成后发送，页数按实际图片数修正，必然准确
- 使用本地缓存时同样发送详情，是否发送仅受「发送漫画信息」开关控制

---

## v5.3.0 (2026-09-22)

### ✨ 变更

- **JM 命名优先使用简短名**：图片目录与 PDF 文件名统一为 `JM<ID>-<标题>`，标题优先取含中文的 `oname`（原始名），为空或不含中文时回退完整标题
  - 例：`JM1210143-贝蒂喜欢恶作剧2`，不再是冗长的完整标题
- **JM 消息流程调整**：
  1. 先单独发送一条漫画信息（ID、标题、作者、页数、简介），是否发送由「发送漫画信息」开关控制
  2. 再发送 `JM<ID> 开始下载…`
  3. 下载完成后按「下载后发送 PDF」开关决定是否发送文件
- **消息标题精简**：消息中的标题优先使用简短名，并限制在 20 字符以内；消息仅用于展示，不做非法字符清洗
- 页数与简介为空时，不在漫画信息中显示对应行

---

## v5.2.1 (2026-09-21)

### 🐛 修复

- 统一 JM 画质配置的代码兜底默认值为 75，与 `modules/jm/config.yaml` 保持一致

---

## v5.2.0 (2026-09-21)

### ✨ 新增

- **配置外置**：默认配置与界面字段定义从脚本移入各自模块的 `config.yaml`，改默认值不再需要动代码，也不会影响用户已保存的配置
  - JM 的下载项、默认值与 Pages 字段定义 → `modules/jm/config.yaml`
  - MiMo 与华数的模板变量说明 → 各自的 `config.yaml`
  - YAML 解析器升级为支持任意层级嵌套
- **JM 下载异常分类提示**：
  - 漫画不存在 → 提示检查 ID，若仅登录可见则填写 Cookie
  - 站点连接失败 → 提示稍后重试或配置代理
  - 部分图片失败 → 明确告知未生成不完整 PDF
- **JM PDF 画质可调**：新增 `jm_jpeg_quality`（默认 75），原图保持 webp 下载，生成 PDF 前再二次压缩为 JPEG
  - 实测 26 页漫画：质量 50→5.7 MB、75→7.7 MB、90→11.3 MB

### 📝 信息完善

- `info.json` 新增 `oname`（原始名）、`works`（作品系列）、`actors`（登场人物）、`page_count`（页数，以下载实际页数修正）、`description`（简介）

### ⚡ 变更

- JM 图片恢复为站点原图格式（webp），不再在下载阶段转码；压缩统一在生成 PDF 时进行

---

## v5.1.2 (2026-09-21)

### ⚡ 优化

- **JM 下载 PDF 体积**：下载图片时即解码并转存为 JPEG，PDF 可直接嵌入而不再被无损转码
  - 实测同一部漫画（26 页）：PDF 由 **32.89 MB 降至 8.08 MB**，与图片总体积基本持平
  - 8 MB 已低于默认 10 MB 上限，不再出现「文件过大未发送」

### 🐛 修复

- JM 图片收集按文件名去重（同名的多格式文件只取最新一份），避免 PDF 出现重复页

---

## v5.1.1 (2026-09-21)

### 🐛 修复

- **JM 重复页**：图片收集只扫描当前约定的图片目录，不再把历史结构（`images/`、`pdf/`）中的旧图片重复计入 PDF
- **JM 目录大小写**：漫画根目录统一规范为大写 `JM<ID>`，历史遗留的小写目录会在下载时自动改名
- **JM 历史残留**：新结构图片就绪后自动清理同漫画下的 `images/`、`pdf/` 旧目录，避免重复占用磁盘
- **JM 历史缓存**：PDF 查找兼容 `<漫画根目录>/pdf/*.pdf` 旧结构
- **JM 文件名**：PDF 名与图片目录名保持一致，保留方括号等可读字符，非法字符替换为下划线
- **MiMo 账号卡片**：整张卡片均可点击打开配置页（此前只有内部区域可点）
- **MiMo 标签栏**：改为换行排列，不再出现横向滚动条
- **MiMo 密码字段**：账号密码与各类 Token 支持显示 / 隐藏切换
- **MiMo 设备字段**：设备标识与 User-Agent 可分别「恢复默认」，不再共用一次重置

### ♻️ 变更

- MiMo 默认 User-Agent 调整为 Android 客户端标识
- 华数模块移除「接口地址」配置项（接口地址固定于源码，配置无实际作用）

---

## v5.1.0 (2026-09-21)

### ✨ 新增

- JM 下载新增「返回漫画信息」开关，**默认关闭**：关闭后消息中只显示漫画 ID，避免不适宜的标题被发送到聊天引发风控

### ♻️ 界面重构（Pages）

- 模块页面改为标签式布局：「账号管理」「模板变量」「模块设置」各自独立成标签
- 账号编辑窗改为「账号配置」「消息模板」两个标签
- MiMo 账号配置按凭据方式分为三个标签：账号密码登录 / PassToken / ServiceToken
- 设备标识与 User-Agent 移入账号配置，未填写时保存自动填充插件默认值，并提供「恢复默认」按钮
- 华数查询页面结构与 MiMo 保持一致

### 🐛 修复

- 移除 JM 下载结果中的文件路径提示

### 📁 目录结构变更

- JM 下载目录统一为 `<数据目录>/JMDownload/JM<ID>/`：
  - 图片 → `JM<ID>/JM<ID>-漫画名/`
  - PDF → `JM<ID>/JM<ID>-漫画名.pdf`
  - 漫画信息 → `JM<ID>/info.json`
- MiMo 模块级「默认设备标识 / 默认 User-Agent」配置项移除，改为账号级配置

---

## v5.0.0 (2026-09-21)

### ♻️ 架构重构：四个功能全面模块化

#### 模块体系

- 四个功能各自成为独立模块，均继承 `core.module.ModuleBase`
  - `mimo` — 小米 MiMo 用量查询
  - `wasu` — 华数广电流量 / 话费查询
  - `jm` — JMComic 漫画下载
  - `update` — 插件自身更新（原 `updater.py` 迁入）
- 新增 `core/result.py`：查询结果只需实现 `build_variables()`，模板渲染与异常兜底由基类统一处理
- `ModuleBase` 重写为统一契约：元信息 + 能力声明（`supports_accounts` / `template` / `query` / `login` / `test`）+ 配置 / 账号 / 模板 / 查询 / 指令 / Pages 接口
- 新增功能只需在 `modules/` 下建包并在 `main.py` 的模块清单登记一行，Pages 依据 schema 自动渲染，无需改动前端
- 删除遗留的 `base.py`（内容并入 `core/result.py` 并真正启用抽象方法检查）

#### 配置体系

- 模块启用开关统一交给 AstrBot 原生配置：`mimo_enabled` / `wasu_enabled` / `jm_enabled` / `update_enabled`
- 模块自身配置全部迁移到 Pages 管理，持久化到各自目录的 `config.json`
- 更新代理与重试次数从 AstrBot 配置迁移到「插件更新」模块的 Pages 配置
- **禁用的模块不加载，其指令与 Pages 配置页同时隐藏**

#### 缺陷修复

- **JM 下载**：修正对 jmcomic 的错误用法（原实现把 `episode_list` 的元组当对象遍历，必然抛 `AttributeError`），改用 jmcomic 原生下载器
- **JM 配置**：并发 / 代理 / Cookie / 超时 / 重试现在通过 `JmOption` 真正生效（此前 7 个配置项全部无效）
- **JM 进度**：改用 `asyncio.run_coroutine_threadsafe` 从下载线程安全转发进度（原先在线程中取事件循环必然失败）
- **JM 性能**：图片下载与 PDF 生成都进入线程池，不再阻塞 AstrBot 事件循环
- **JM 缓存**：兼容旧版下载目录结构，历史 PDF 重新可被识别
- **JM 提示**：文件超过大小上限时给出文件实际位置
- **华数**：校验接口业务码，凭据失效时提示「token 错误，请重新填写」，不再抛出 `KeyError: 'data'`
- **华数**：新增凭据测试接口，可在保存前验证
- **MiMo**：收紧认证失效判定，避免把普通提示误判为凭据过期
- **账号管理**：删除改用文件名定位（原先依赖数组下标与磁盘顺序），并防止同名账号互相覆盖
- **Pages**：修复华数模板预览与变量标签因元素 id 拼写不一致而永久空白
- **Pages**：修复保存失败被「假成功」覆盖、测试按钮静默写库、JM 文件上限填 0 变 10
- **Pages**：所有插值统一转义，消除属性注入与显示截断
- **Pages**：账号变量配置改为模块声明驱动，用户新增的变量不再刷新即丢失

#### 代码精简

- 合并 `mimo` 与 `wasu` 中重复的 YAML 解析、路径与文件工具到 `common/`
- 删除 `pages/template-editor/modules/` 下 7 个从未被引用的死文件（含 `registry.js`）
- Pages 前端由 2172 行精简为 2 个文件（`index.html` + `core.js`），改为 schema 驱动

---

## v4.0.1 (2026-09-21)

### 🐛 修复（MiMo 模块）

- 修复 MiMo 限额变量无法渲染的问题
  - `{tpm}` / `{rpm}` / `{concurrency}` 现从接口返回的 `accountRateLimit` 读取
  - 限额字段缺失时显示 `-`，不再抛出 `KeyError` 导致「格式化错误」
- 修复 `query_mimo()` 引用不存在的 `api.balance_url` / `api.usage_url` 配置项导致的潜在崩溃
  - 两个接口地址改为必填参数，移除已失效的配置回退逻辑
- 修复 MiMo 重新登录后仍使用旧 `userId` 重试查询的问题

---

## v4.0.0 (2025-09-XX)

### ♻️ 重大重构：模块化架构

- **全新模块化架构**：采用分层设计，各功能模块独立管理
  - `core/` 核心框架层：模块基类、注册中心、总管理器
  - `modules/` 功能模块层：MiMo、华数广电、JMComic
  - `common/` 通用工具层：公共工具函数

### 🏗️ 架构设计原则

1. **分模块**：不同功能分模块添加，总管理模块管理不同模块与 AstrBot 之间的通信
2. **模块管理**：每个模块有自己的管理模块，和总管理模块对接
3. **模块自治**：各模块自己管理自己的内容（配置保存读取、下载等）
4. **模块隔离**：模块之间互不干扰，需要联系通过总管理模块联系

### 📁 新增文件

- `core/__init__.py` - 核心框架模块导出
- `core/module.py` - 模块基类（ModuleBase）
- `core/registry.py` - 模块注册中心（ModuleRegistry）
- `core/manager.py` - 总管理器基类（PluginManager）
- `modules/__init__.py` - 功能模块导出
- `modules/mimo/` - MiMo 平台模块（重构）
- `modules/wasu/` - 华数广电模块（重构）
- `modules/jm/` - JMComic 下载模块（重构）

### 🎯 架构改进

```
v3.x 架构：                      v4.0 架构：
main.py (914行)                  main.py (重构)
  ├─ 命令处理                      └─ 总管理器
  ├─ 账号管理                           ├─ 模块注册
  └─ Web API                           └─ 指令分发
                                 
mimo/                            core/
  └─ manager.py                      ├─ module.py (模块基类)
                                     ├─ registry.py (注册中心)
wasu/                                  └─ manager.py (总管理器)
  └─ manager.py                  
                                 modules/
jm/                                  ├─ mimo/ (MiMo模块)
  └─ downloader.py                   ├─ wasu/ (华数模块)
                                     └─ jm/ (JM模块)
```

### ✨ 扩展性改进

- 添加新平台只需在 `modules/` 目录下创建新模块
- 模块自动注册到注册中心，无需修改主入口
- 模块间通过注册中心通信，保持松耦合

---

## v3.25.0 (2025-01-XX)

### ♻️ 界面调整
- 变量配置移至各自的账号页面内
- MiMo 变量配置在 MiMo 账号页面
- 华数变量配置在华数账号页面
- 删除独立的变量配置标签页

---

## v3.24.0 (2025-01-XX)

### ♻️ 界面重构
- 点击账号卡片打开编辑模态框（包含消息模板配置）
- 变量配置单独放在一个标签页
- 删除账号卡片上的编辑按钮，只保留删除按钮
- 删除按钮使用 stopPropagation 防止触发卡片点击事件

### 🎯 改进
- 界面更简洁，操作更直观
- 账号卡片可点击，交互更自然

---

## v3.23.0 (2025-01-XX)

### ♻️ 界面重构
- 将 MiMo 和华数配置分成独立页面
- 每个页面包含账号管理和变量配置
- 删除独立的变量配置页面
- 修复登录索引无效的问题

### 🎯 改进
- 界面更清晰，每个平台独立配置
- 变量配置集成到各自的平台页面
- 默认模板编辑和预览功能

---

## v3.22.0 (2025-01-XX)

### ♻️ 界面重构
- MiMo 和华数广电账号配置界面分开
- 登录功能集成到添加/编辑账号流程中
- 删除独立的登录按钮和登录模态框
- MiMo 添加时支持账号密码登录或 ServiceToken 两种方式
- 华数广电添加时直接填写配置信息

### 🎯 改进
- 添加 MiMo 账号时自动完成登录
- 支持 OTP 验证码输入
- 界面更清晰，操作更直观

---

## v3.21.0 (2025-01-XX)

### 🐛 修复
- 修复 MiMo 登录 OTP 验证码流程
- 登录时如果需要验证码，会显示验证码输入框
- 支持两步登录：先输入账号密码，收到验证码后再输入验证码

### ✨ 改进
- OTP 验证码输入框默认隐藏，需要时自动显示
- 验证码输入后直接提交，无需重新输入账号密码

---

## v3.20.0 (2025-01-XX)

### ✨ 新增
- 网页管理界面添加 MiMo 登录功能
- 支持两种登录方式：
  - 账号密码登录（支持 OTP 验证码）
  - 直接使用 ServiceToken
- 未登录的 MiMo 账号显示"登录"按钮
- 登录状态实时更新

### 🎯 改进
- 添加账号后可直接在网页登录，无需使用命令
- ServiceToken 方式适用于已有 Token 的情况

---

## v3.19.0 (2025-01-XX)

### ♻️ 简化命令
- 精简 MiMo 命令，只保留查询功能
- 精简华数命令，只保留 list 和 del 功能
- 删除所有登录相关命令，登录改为网页管理界面操作
- 支持使用账号名称代替序号

### 🎯 保留的命令
- `/query mimo` — 查询所有 MiMo 账号
- `/query mimo <序号或名称>` — 查询指定 MiMo 账号
- `/query wasu list` — 列出所有华数账号
- `/query wasu del <序号或名称>` — 删除华数账号

### ❌ 删除的命令
- `/query mimo login` — 已移至网页管理界面
- `/query mimo list` — 已移至网页管理界面
- `/query mimo del` — 已移至网页管理界面
- `/query wasu` — 已移至网页管理界面
- `/query wasu <序号>` — 已移至网页管理界面
- `/query wasu login` — 已移至网页管理界面

---

## v3.18.0 (2025-01-XX)

### ♻️ 优化
- MiMo 登录失败时账号仍然保存，但标记为未登录
- 查询时自动跳过未登录的账号，避免无效请求
- 登录失败后提示账号已保存，查询时将跳过

### 🎯 逻辑变更
- `/query mimo` 查询所有账号时，自动跳过未登录的账号
- `/query mimo <序号>` 查询单个账号时，如果未登录则提示登录
- `/query mimo login` 登录失败时，账号仍保存但 serviceToken 为空

---

## v3.17.0 (2025-01-XX)

### ♻️ 重大重构
- 采用管理器架构设计，将各个功能模块化
- 新增 JMManager 管理器，协调下载器、转换器和缓存管理器
- 下载器、PDF转换器、缓存管理器独立且可插拔
- 支持扩展新的下载器和转换器

### 📁 新增模块
- `jmcomic_downloader/` - JMComic 下载管理器
  - `manager.py` - JM 管理器核心类
  - `downloaders/` - 下载器模块
    - `base.py` - 下载器基类
    - `jmcomic.py` - JMComic 下载器实现
  - `converters/` - 转换器模块
    - `base.py` - 转换器基类
    - `pdf.py` - PDF 转换器实现
  - `cache/` - 缓存管理模块
    - `manager.py` - 缓存管理器

### 🎯 架构设计
```
JMManager（管理器）
├── Downloader（下载器）
│   └── JMComicDownloader - 从 JMComic 网站下载漫画图片
├── PDFConverter（PDF转换器）
│   └── PDFConverter - 将图片转换为 PDF 文件
└── CacheManager（缓存管理器）
    └── CacheManager - 管理本地缓存和信息
```

### 🐛 修复
- 修复 PDF 转换器无法找到子目录中图片的问题

---

## v3.16.0 (2025-01-XX)

### ♻️ 重构
- 将 JMComic 下载功能拆分为独立模块 `jmcomic_downloader`
- 核心下载和图片转 PDF 功能解耦，可独立使用
- 新增独立模块的配置管理、数据模型和工具函数
- 原插件 `jm.py` 改为适配器，兼容原有接口
- 支持脱离 AstrBot 框架单独使用 JMComic 下载功能

### 📁 新增文件
- `jmcomic_downloader/` - 独立 JMComic 下载模块
  - `__init__.py` - 模块初始化
  - `core.py` - 核心下载和 PDF 生成功能
  - `config.py` - 配置管理
  - `models.py` - 数据模型
  - `utils.py` - 工具函数
  - `README.md` - 使用文档

### 🎯 架构改进
```
v3.15.0 架构：                    v3.16.0 架构：
astrbot_plugin_resource_query/    astrbot_plugin_resource_query/
└── jm.py (816行)                 └── jm.py (适配器)
    ├─ 下载逻辑                      └─ 接口适配
    ├─ PDF 生成
    └─ 缓存管理                   jmcomic_downloader/ (独立模块)
                                      ├─ core.py (核心功能)
                                      ├─ config.py (配置)
                                      ├─ models.py (模型)
                                      └─ utils.py (工具)
```

---

## v3.14.0 (2025-01-XX)

### ♻️ 优化
- 变量配置按平台分组存储：`config/mimo/var_config.json` 和 `config/wasu/var_config.json`
- JM 下载配置独立存储：`config/jm/config.json`
- JM 配置保存后自动重新加载，无需重启插件
- 自动兼容旧版 AstrBot 配置文件

### 📁 最终目录结构
```
config/
├── mimo/
│   ├── 测试账号.json
│   ├── 测试账号.txt
│   └── var_config.json        ← MiMo 变量配置
├── wasu/
│   ├── 13800138000.json
│   ├── 13800138000.txt
│   └── var_config.json        ← 华数变量配置
└── jm/
    └── config.json            ← JM 下载配置
```

---

## v3.13.0 (2025-01-XX)

### ♻️ 优化
- 配置文件按平台分组存储：`config/mimo/` 和 `config/wasu/`
- 每个平台目录下存放该平台的配置文件和模板文件
- 变量配置 `var_config.json` 存放在 `config/` 根目录
- 自动迁移旧目录结构的配置文件

### 📁 新目录结构
```
config/
├── mimo/
│   ├── 测试账号.json
│   └── 测试账号.txt
├── wasu/
│   ├── 13800138000.json
│   └── 13800138000.txt
└── var_config.json
```

---

## v3.12.0 (2025-01-XX)

### ♻️ 优化
- JMComic PDF 文件和图片直接存放在各自的漫画目录下（无 images 子目录）
- PDF 文件使用规范命名（如 `JM123456-漫画名.pdf`），与发送文件名一致
- 自动迁移旧位置的文件到新结构
- 清理临时目录，减少磁盘占用

---

## v3.11.0 (2025-01-XX)

### ✨ 新增
- Pages 管理界面新增「JM 设置」标签页
- 支持在 Web 界面中配置 JMComic 下载参数
- 配置项包括：启用/禁用、发送文件、Cookie、代理、超时、重试、并发等

---

## v3.10.1 (2025-01-XX)

### ✨ 新增
- 支持 `/query update force` 强制重新安装（即使版本相同）
- 更新帮助信息

---

## v3.10.0 (2025-01-XX)

### ✨ 新增
- 本地缓存支持：已下载的漫画不会重复下载
- 漫画信息本地缓存：已获取的信息保存到 info.json
- 支持 `redownload` 参数强制重新下载
- 检测到本地缓存时显示缓存状态

### 使用方法
- `/jm 123456` - 下载或使用本地缓存
- `/jm 123456 redownload` - 强制重新下载

---

## v3.9.4 (2025-01-XX)

### ♻️ 优化
- 不再清理下载的漫画文件，保留在 JMDownload 目录
- 下载前先发送漫画信息（名称、作者、章节、图片数）
- 消息中移除表情符号，改用纯文本和颜文字

---

## v3.9.3 (2025-01-XX)

### 🐛 修复
- 修复进度回调不工作的问题
- 改用文件监控方式报告下载进度

---

## v3.9.2 (2025-01-XX)

### ✨ 新增
- JM 下载添加实时进度展示
- 显示下载进度条和百分比
- 显示当前下载章节和图片数量
- 进度消息自动更新，避免刷屏

---

## v3.9.1 (2025-01-XX)

### ♻️ 优化
- JM 下载文件存储位置改为 AstrBot 数据目录下的 `JMDownload/` 文件夹
- 下载的 PDF 文件保留在 `JMDownload/ready/` 目录，不会自动删除
- 临时下载目录在 1 小时后自动清理

---

## v3.9.0 (2025-01-XX)

### ✨ 新增
- 新增 JMComic 漫画下载功能（`/jm <ID>`）
- 仅支持私聊使用，通过私聊发送 PDF 文件
- 支持配置是否发送文件、Cookie、代理、超时、重试等
- 新增 `jm.py` 模块处理 JMComic 下载
- 新增 `jmcomic` 和 `img2pdf` 依赖

### 📝 配置项
- `jm_enabled`: 启用/禁用 JM 下载功能
- `jm_send_file`: 是否发送 PDF 文件
- `jm_cookies`: JMComic Cookie
- `jm_proxy`: JMComic 代理
- `jm_timeout`: 请求超时
- `jm_retry_times`: 重试次数
- `jm_image_threads`: 图片下载并发数
- `jm_photo_threads`: 章节下载并发数
- `jm_max_concurrent`: 同时下载数量

---

## v3.8.4 (2025-01-XX)

### ♻️ 优化
- 增强主页面响应式设计
- 账号卡片、变量配置表格、导航标签等全面适配
- 按钮、表单、模态框在小屏幕下优化显示
- 添加表格水平滚动支持（防止表格撑开页面）

---

## v3.8.3 (2025-01-XX)

### ♻️ 优化
- 添加响应式设计，支持不同窗口大小
- 1024px以下：模板编辑器和变量配置改为单列布局
- 768px以下：表单改为单列，模态框占满更多空间
- 480px以下：进一步缩小间距和字体，适配小屏幕

---

## v3.8.2 (2025-01-XX)

### ♻️ 优化
- 长行消息在编辑窗口和预览窗口内部水平滚动，不会撑开整个界面
- 编辑窗口和预览窗口宽度固定，不会被内容影响
- 添加 `overflow: hidden` 防止内容溢出

---

## v3.8.1 (2025-01-XX)

### 🐛 修复
- 修复拖动调整编辑框高度时预览区域比编辑区域矮的问题
- ResizeObserver 改用 offsetHeight 获取完整高度（包含 padding 和 border）

---

## v3.8.0 (2025-01-XX)

### ✨ 新增
- 变量配置支持添加和删除变量
- 每个变量新增「默认值」字段，用于模板预览
- 变量配置页面改为表格布局，更清晰
- 添加变量时支持自定义名称、描述和默认值

### ♻️ 优化
- 模板预览使用变量的默认值填充
- 模板编辑框高度变化时自动同步到预览区域
- 移除不再需要的 `sample_data` 字段

---

## v3.7.1 (2025-01-XX)

### ♻️ 优化
- 「恢复默认」按钮移至「消息模板」标签同一行
- 变量标签移至模板编辑和预览区域下方
- 变量配置新增「显示在快速插入区域」选项
- 只有勾选的变量才会显示在快速插入区域

---

## v3.7.0 (2025-01-XX)

### ✨ 新增
- 添加顶部导航标签（账号管理 / 变量配置）
- 新增变量配置页面，支持自定义变量的中文描述
- 新增 `/template-vars` POST API 用于保存变量配置
- 变量配置持久化到 `var_config.json`

### ♻️ 优化
- 模板编辑器和预览窗口使用等宽布局
- 预览窗口高度同步编辑窗口
- 变量标签显示中文描述而非变量名

---

## v3.6.1 (2025-01-XX)

### ♻️ 重构
- Pages 前端的变量定义和示例数据改为从 API 动态获取
- 新增 `/template-vars` API 端点，从模板文件中解析变量
- 移除前端硬编码的 `VARIABLES` 和 `SAMPLE_DATA`

---

## v3.6.0 (2025-01-XX)

### ♻️ 重构
- 默认模板从模板文件夹动态读取，不再硬编码在代码中
- `mimo.py` 和 `wasu.py` 中的 `_DEFAULT_TEMPLATE` 改为从 `templates/` 文件夹加载
- `WasuPlatform` 新增 `plugin_dir` 参数，支持加载默认模板
- 移除废弃的 `@register` 装饰器和硬编码版本号

---

## v3.5.4 (2025-01-XX)

### ✨ 优化
- 删除账号时显示自定义确认对话框（兼容 iframe sandbox 策略）
- 所有平台共享同一个序号计数器（账号001-999）
- 序号超过 999 后从 001 开始循环

---

## v3.5.2 (2025-01-XX)

### 🐛 修复
- 修复旧账号没有 name 字段导致删除失败的问题
- 读取账号时自动为没有名称的账号填充默认名称并保存到磁盘
- 确保所有账号都有唯一的文件名，避免文件名冲突

---

## v3.5.1 (2025-01-XX)

### 🐛 修复
- 简化文件名生成逻辑，直接使用账号名称
- 添加账号时如果没有填写名称，自动生成默认名称（如：账号001）
- 前端和后端同步支持自动命名

---

## v3.5.0 (2025-01-XX)

### 🐛 修复
- 修复账号删除功能无法正常工作的问题
  - 修复 `_generate_default_name()` 依赖文件系统计数导致文件名不稳定
  - 文件名生成改为使用账号的稳定标识符（account/phone），不再依赖磁盘文件计数
  - 新增文件名冲突检测，避免多个无名账号生成相同文件名
- 修复 `save_all_accounts()` 中先写入后删除的竞态条件

### ✨ 新增
- 新增 `/config/delete` API 端点，支持专用的账号删除操作
- `AccountManager` 新增 `delete_account()` 方法，通过平台和序号精确删除账号
- 前端删除改用专用 API，删除后从服务器重新加载确保数据同步

### ♻️ 优化
- 简化命令行删除逻辑，使用 `AccountManager.delete_account()` 统一处理
- 删除操作后前端自动刷新账号列表，确保 UI 与后端一致

---

## v3.4.1 (2025-01-XX)

### 🔧 优化
- 配置 Git 提交身份为「御命」

---

## v3.4.0 (2026-XX-XX)

### ✨ 新增
- 恢复 AstrBot 原生配置界面，仅管理更新代理和重试次数
- 账号配置统一由 Pages 界面管理

---

## v3.3.0 (2026-XX-XX)

### ✨ 新增
- 移除 AstrBot 原生配置界面，所有配置统一由 Pages 管理
- 切换平台时自动切换消息模板（总是加载对应平台的默认模板）
- 保存时始终保存消息模板（即使是默认模板或未修改的模板）

### ♻️ 优化
- 模板管理改进：切换平台时总是加载该平台的默认模板
- 模板保存改进：始终保存模板文件，即使内容为空

---

## v3.2.0 (2026-XX-XX)

### ✨ 新增
- 新增 `/templates` API 端点，从 `templates/` 文件夹动态加载默认模板
- Pages 管理界面完全重写，不再依赖 AstrBot 原生配置界面

### ♻️ 重构
- 平台切换时自动同步消息模板
  - 切换平台时自动加载对应平台的默认模板
  - 编辑账号时保留账号自己的模板
- 保存时始终保存消息模板（即使未修改）
- 默认模板从 `templates/` 文件夹动态读取，方便修改

### 🎨 界面优化
- 平台选择改为标签式切换，更直观
- 模板编辑器支持实时预览
- 变量标签点击即可插入

---
## v3.1.1 (2026-XX-XX)

### 🐛 修复
- 修复查询时配置文件自动增长的问题
  - `template` 字段不再保存到 JSON 配置文件，仅保存到 TXT 模板文件
  - 优化查询流程，减少不必要的文件写入

### ⚡ 性能优化
- 移除查询循环中的冗余 `save_all_accounts()` 调用
- 单账号查询时减少一次文件写入

---

## v3.1.0 (2026-XX-XX)

### ♻️ 重构
- 新增 `account.py` - 账号管理模块
  - 集中管理所有账号的增删改查
  - 集中管理配置文件和模板文件的读写
  - 提供跨平台的账号筛选方法
- 精简 `main.py` - 从 712 行减至 509 行（减少 29%）
  - 仅保留命令处理和协调逻辑
  - 账号管理委托给 AccountManager

### 📁 文件变更
- 新增 `account.py` - 账号管理模块（151行）
- 修改 `main.py` - 使用 AccountManager，代码更简洁

### 🎯 架构改进
```
v3.0.0 架构：              v3.1.0 架构：
main.py (712行)            main.py (509行)    ← 精简
  ├─ 命令处理                └─ 命令处理
  └─ 账号管理              
                          account.py (151行)  ← 新增
                            └─ 账号管理
```

---

## v3.0.0 (2026-XX-XX)

### ♻️ 重构
- 整合 MiMo 查询代码到统一的 `mimo.py` 模块
- 新增 `MimoPlatform(BasePlatform)` 类，统一管理 MiMo 查询和登录
- 新增 `MimoResult(QueryResult)` 类，封装 MiMo 结果格式化
- 将 `MiAccount` 登录类从 `mi_account.py` 迁移到 `mimo.py`
- 将 `LimitTracker` 限额追踪从 `query.py` 迁移到 `mimo.py`
- 将所有同步凭据操作封装为 `_sync_ensure_account` 等独立函数
- `MimoPlatform.ensure_account` 和 `re_login_account` 使用 `run_in_executor` 避免阻塞事件循环

### 📁 文件变更
- 新增 `mimo.py` - MiMo 平台统一模块
- 删除 `query.py` - 代码已整合到 `mimo.py`
- 删除 `mi_account.py` - 代码已整合到 `mimo.py`

### 🎯 代码质量
- MiMo 相关的所有逻辑现在集中在 `mimo.py` 中，便于维护
- 与 `wasu.py` 保持一致的设计模式（Platform + Result + BasePlatform）
- 消除了 `main.py` 中的 MiMo 业务逻辑，仅保留命令处理和账号管理

---

## v2.9.0 (2026-XX-XX)

### ✨ 优化
- 整合 mimo 登录和查询到一个脚本
- 默认模板以文件形式保存在 `templates/` 目录
- 不同平台保存不同的模板文件
- 保存配置时自动保存模板文件（与配置文件同名）

### 📁 新增文件
- `templates/mimo_default.txt` - MiMo 默认模板
- `templates/wasu_default.txt` - 华数默认模板

---

## v2.8.5 (2026-XX-XX)

### ✨ 优化
- 配置文件名使用「平台_账号名称」格式
- 未填写名称时自动生成默认名称（如：账号001）

---

## v2.8.4 (2026-XX-XX)

### 🐛 修复
- 修复 `query update` 指令显示的当前版本不正确的问题
- 版本号现在从 metadata.yaml 动态读取

---

## v2.8.3 (2026-XX-XX)

### 🐛 修复
- 修复版本检查使用 GitHub API 导致的 403 错误
- 改用 raw.githubusercontent.com 直接获取 metadata.yaml

---

## v2.8.2 (2026-XX-XX)

### 🐛 修复
- 修复旧版 accounts.json 迁移时的类型错误
- 添加数据类型检查，防止非 dict 类型数据导致崩溃

---

## v2.8.1 (2026-XX-XX)

### 🐛 修复
- 修复更新脚本中的硬编码版本号问题
- 版本号现在从 metadata.yaml 动态读取
- 修复仓库名称不正确的问题

---

## v2.8.0 (2026-XX-XX)

### ✨ 优化
- 每个账号单独保存一份配置文件
- 配置文件命名：`{platform}_{identifier}.json`
- MiMo 账号使用账号名，华数账号使用手机号
- 自动迁移旧版 accounts.json 配置

---

## v2.7.0 (2026-XX-XX)

### ✨ 优化
- 账号配置保存到 `data/plugin_data/astrbot_plugin_resource_query/accounts.json`
- 插件更新/重装时配置不会丢失
- 兼容旧版本配置迁移

---

## v2.6.1 (2026-XX-XX)

### 🐛 修复
- 修复缺少 `import os` 导致插件加载失败的问题

---

## v2.6.0 (2026-XX-XX)

### ✨ 优化
- 添加设备标识和 User-Agent 字段到账号编辑界面
- 自动为缺少 device_id 和 ua 的 MiMo 账号填充默认值
- 默认值从配置文件读取，可在 WebUI 中自定义
- 修复配置保存问题

---

## v2.5.4 (2026-XX-XX)

### 🐛 修复
- 修复"用户已经被封禁"错误导致查询中断的问题
- 该提示是小米 API 的警告信息，账号仍可正常使用

---

## v2.5.3 (2026-XX-XX)

### ✨ 优化
- 编辑区始终显示模板内容（不再显示"留空使用默认"提示）
- 新建账号时编辑区直接显示默认模板
- 编辑账号时如果没有自定义模板，显示默认模板
- 清空模板后保存时自动填充默认模板
- 保证模板始终有内容

---

## v2.5.2 (2026-XX-XX)

### ✨ 优化
- 编辑区和预览区标题对齐（均为独立标签行）
- 切换不同账号时自动同步切换模板
- 变量名与实际 JSON 数据结构一致
- 新增 MiMo tpm/rpm/concurrency 变量
- 新增华数 traffic_detail/voice_detail 变量

---

## v2.5.1 (2026-XX-XX)

### ✨ 优化
- 配色与 AstrBot Dashboard 保持一致
- 模板编辑区与预览区等高显示
- 精简 UI 元素，更紧凑的布局

---

## v2.5.0 (2026-XX-XX)

### ✨ 优化
- 全新 UI 设计，更现代化的界面风格
- 账号卡片式布局，信息展示更清晰
- 移除 WebUI 默认的 accounts 配置项（统一使用 Pages 管理）
- 改进弹窗动画和交互效果
- 优化颜色主题和视觉层次

---

## v2.4.3 (2026-XX-XX)

### ✨ 优化
- 恢复默认模板现在会恢复为插件预设的默认模板
- 加宽模板编辑区域（编辑区:预览区 = 2:1）
- 密码字段支持显示/隐藏切换

---

## v2.4.2 (2026-XX-XX)

### 🐛 修复
- 使用正确的 bridge API 获取和保存配置
- 修复账号列表无法显示的问题
- 默认消息模板直接显示在预览中
- 新增恢复默认模板按钮

---

## v2.4.1 (2026-XX-XX)

### 🐛 修复
- 修复账号列表无法显示的问题（API 路径修正）
- 默认消息模板现在会直接显示在预览中

---

## v2.4.0 (2026-XX-XX)

### ✨ 优化
- 重构账号管理页面 UI
- 消息模板集成到账号编辑中（每个账号独立模板）
- 改进弹窗动画效果
- 优化表单布局和交互

---

## v2.3.0 (2026-XX-XX)

### ✨ 新增
- 插件 Pages 新增账号管理功能
- 支持在 Pages 中添加、编辑、删除账号
- MiMo 和华数广电账号统一管理界面
- 消息模板编辑器优化

---

## v2.2.0 (2026-XX-XX)

### ✨ 新增
- 新增插件 Pages：消息模板编辑器
- 支持实时预览模板效果
- 支持点击变量快速插入
- MiMo 和华数广电模板分开编辑

---

## v2.1.4 (2026-XX-XX)

### ⚡ 优化
- 精简华数广电请求头，仅保留必要的 User-Agent 和 content-type

---

## v2.1.3 (2026-XX-XX)

### ✨ 改进
- 消息模板默认显示预设内容，不再为空
- 使用代码编辑框（editor_mode）编辑模板，支持语法高亮
- 使用深色主题（vs-dark）

---

## v2.1.2 (2026-XX-XX)

### 🐛 修复
- 移除模板字段的 invisible 属性，现在可以在 WebUI 中编辑消息模板

---

## v2.1.1 (2026-XX-XX)

### 🐛 修复
- 移除无效的 `disable_reset` 配置（AstrBot 不支持此属性）

---

## v2.1.0 (2026-XX-XX)

### 🔧 优化
- 消息模板从全局配置移至每个账号的 `template` 字段
- 每个账号现在可以有独立的消息输出格式
- 模板留空时自动使用默认模板

### 📝 配置变更
- 移除全局 `mimo_template` 和 `wasu_template` 配置项
- MiMo 账号新增 `template` 字段（高级设置中）
- 华数账号新增 `template` 字段（高级设置中）

---

## v2.0.0 (2026-XX-XX)

### 🆕 新增功能
- 插件更名为「资源查询」，支持多平台查询
- 新增华数广电平台支持（流量/通话/余额查询）
- 统一的查询框架，便于扩展新平台
- 新增 `base.py` 基础框架模块
- 新增 `wasu.py` 华数广电查询模块

### 🔧 重构
- 重构指令系统，使用 `/query` 统一入口
- 重构配置结构，MiMo 和华数账号分开管理
- 更新 `_conf_schema.json`，支持华数账号配置

### 📝 指令变更
- `/mimo` → `/query mimo`
- `/query wasu` — 华数广电查询
- `/query update` — 检查更新

### ⚠️ 注意事项
- 配置结构变更，需要重新配置账号
- 原 `/mimo` 指令已弃用，请使用 `/query mimo`

---

## v1.7.0 (2026-08-21)

- 余额消息支持模板，使用 template.txt 自定义格式
- 新增默认模板 template.txt
- 模板变量：{label} {balance} {gift_balance} {input_token} {output_token} {cache_token} {monthly_cost} {total_cost}
- 限额项（TPM/RPM/并发）有变化时自动追加

## v1.6.4 (2026-08-21)

- 移除 constants.py，常量直接硬编码在各模块中
- 环境变量配置移至 .env 文件（MIMO_GH_PROXY、MIMO_DEVICE_ID、MIMO_UA）
- 新增 .env.example 示例文件

## v1.6.3 (2026-08-21)

- 常量全部硬编码，仅 proxy/device_id/ua 走环境变量

## v1.6.2 (2026-08-21)

- 精简环境变量：仅保留 MIMO_GH_PROXY、MIMO_DEVICE_ID、MIMO_UA
- 移除 defaults.json 加载逻辑，统一使用环境变量

## v1.6.1 (2026-08-21)

- 常量改为环境变量优先，保留兜底默认值
- 支持的环境变量：MIMO_ACCOUNT_BASE、MIMO_BALANCE_URL、MIMO_USAGE_URL、MIMO_PLUGIN_VERSION、MIMO_PLUGIN_NAME、MIMO_REPO_OWNER、MIMO_REPO_NAME、MIMO_GITHUB_API、MIMO_GH_PROXY、MIMO_DEVICE_ID、MIMO_UA

## v1.6.0 (2026-08-16)

- 代码重构：拆分为独立模块
  - constants.py：常量、默认值
  - http_utils.py：HTTP 工具（cookie、opener、代理、重试）
  - mi_account.py：小米登录（MiAccount、异常类）
  - query.py：API 查询、报告格式化、限额记录
  - updater.py：自动更新（检查、下载、重载）
  - main.py：插件入口（指令处理）
- 新增 __init__.py 作为包标识

## v1.5.2 (2026-08-16)

- 分隔线长度从 22 缩短为 16

## v1.5.1 (2026-08-15)

- 修复 passToken 被误清的问题：仅在 code=70016 时确认过期并清空
- 其他非 0 code（网络/临时错误）保留 passToken 不清空

## v1.5.0 (2026-08-15)

- 账号密码不再是必须项，仅在 passToken 失效时作为可选后备
- 优先级：serviceToken → passToken → account+password
- 全部失败时提示“令牌过期，请使用 /mimo login 重新登录”
- _ensure_account 和 _re_login_account 逻辑统一

## v1.4.6 (2026-08-15)

- 查询失败时（含 serviceToken 过期、返回无效数据）自动通过 passToken 重新获取 serviceToken 并重试
- 重试条件扩大：不再仅限于 401 错误，任何无效响应均触发重登录
- serviceToken 过期问题的彻底修复

## v1.4.4 (2026-08-13)

- TPM/RPM/并发改为与上次查询结果对比，有变化时才显示
- 限额数据持久化到 last_limits.json

## v1.4.3 (2026-08-13)

- 余额单位统一移到末尾（206.98元）
- TPM/RPM/并发无值时自动隐藏

## v1.4.2 (2026-08-13)

- 移除子项图标，统一简洁风格
- 标签列固定宽度，数值列自动对齐
- 使用半角空格 rpad 替代全角空格，兼容所有平台
- 分隔线改为半角 ─

## v1.4.1 (2026-08-13)

- 默认代理改为 https://gh-proxy.cn/（GitHub 代理加速）
- 代理实现改为 URL 前缀拼接方式（适配 gh-proxy 类服务）
- 查询结果格式优化：左对齐，子项缩进 2 个中文字符
- 字段标签与值之间使用全角空格对齐

## v1.4.0 (2026-08-13)

- 自动更新支持网络代理（WebUI 可配置 HTTP/HTTPS/SOCKS5 代理地址）
- 自动更新添加指数退避重试机制（默认 3 次，可配置）
- 所有指令响应前先发送「正在处理」提示，避免用户无意义等待
- 新增 proxy / update_max_retries 配置项
- _new_opener 支持代理参数
- 新增 _retry 通用重试工具函数

## v1.3.0 (2026-08-13)

- **修复 `_query_one` 中使用未定义变量 `ua` 的 BUG**（serviceToken 过期重新登录时会崩溃）
- 新增 `_re_login_account` 方法：serviceToken 过期时自动重新登录并重试查询
- 查询后自动保存账号配置，确保重新获取的凭据持久化
- 移除 `query_mimo` 中遗留的调试 print 输出
- 新增 `_is_valid_response` 工具函数
- 代码重组：按职责分区（凭据管理 / 查询 / 更新 / 指令）
- 版本升至 1.3.0

## v1.2.6 (2026-08-07)

- 移除不必要的 sdkVersion cookie
- 更新 README 文档

- 移除查询 URL 中多余的 ?userId= 参数（cookie 中的 userId 已足够）

- 全局 device_id / UA 为空时自动从 defaults.json 读取并填入配置

- 添加 defaults.json 兜底默认值文件，所有配置为空时自动使用
- 修复空字符串配置不触发 fallback 的问题

- 自动登录失败时显示具体错误原因（密码错误/网络错误），而非笼统的"无有效凭据"

- 账号未指定 device_id/ua 时自动补全全局配置值并持久化
- 配置说明中默认值换行显示

## v1.2.0 (2026-08-07)

- 每个账号支持单独设置设备标识（device_id）和 User-Agent，优先于全局配置
- 新增账号名称（name）字段，优先显示名称而非账号
- 移除脚本中的默认常量，默认值统一在配置 schema 中定义

## v1.1.0 (2026-08-07)

- 配置了账号密码时自动登录，无需手动执行 /mimo login
- 仅在未配置凭据时才提示登录
- OTP 验证码场景给出明确提示

## v1.0.9 (2026-08-06)

- 账号配置改用 template_list 类型（WebUI 有添加按钮和模板）
- 移除 update_source 配置（不需要）
- 更新功能固定使用默认仓库

## v1.0.8 (2026-08-06)

- 新增自定义更新源配置（WebUI 可视化配置）
- 支持配置 GitHub 仓库地址、分支
- 支持启动时自动检查更新
- 支持定时检查更新间隔
- /mimo update 从配置的仓库获取更新

## v1.0.7 (2026-08-06)

- 用量报告每行不超过 18 个中文字符（适配窄屏）
- 每个账号单独发送一条消息
- 大数字自动简化显示（万/亿）
- 移除 format_report_detail（统一为一种格式）

## v1.0.6 (2026-08-06)

- /mimo update 更新后自动重载插件（通过 Dashboard API）
- 无需手动在 WebUI 重载

## v1.0.5 (2026-08-06)

- 新增 /mimo update 指令：检查并更新插件
- 通过 GitHub API 获取最新版本，自动下载并替换插件文件
- 版本号统一为 PLUGIN_VERSION 常量

## v1.0.4 (2026-08-06)

- metadata.yaml 添加 display_name、support_platforms、astrbot_version 字段
- metadata.yaml 添加详细注释
- 添加 logo.png
- 代码通过 ruff 格式化检查
- 自定义异常类替代通用 Exception（LoginError、StsError）
- 修复类型注解（str = None → str | None = None）
- 移除未使用的导入和变量

## v1.0.3 (2026-08-05)

- 支持多账号管理
- 新增指令：/mimo list（列出账号）、/mimo del（删除账号）、/mimo <序号>（查询指定账号）
- /mimo 查询所有账号用量
- /mimo login 支持添加新账号（不覆盖已有账号）
- 配置改为 accounts 列表结构

## v1.0.2 (2026-08-05)

- 凭据存储改为配置文件（WebUI 可视化管理），移除 KV 存储
- 新增 userId/passToken/serviceToken 配置项（自动填入，无需手动填写）
- 配置中无凭据时自动触发账号密码登录
- 修复 `Context` 对象无 `update_config` 属性的错误

## v1.0.1 (2026-08-05)

- 初始版本
- 支持 /mimo 查询 MiMo 平台用量
- 支持 /mimo login 交互式登录（含 OTP 验证码）
- 三级凭据优先级：serviceToken > passToken > account+password
- urllib 实现，零外部依赖