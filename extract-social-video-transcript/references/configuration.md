# 配置与运行环境

## 基础环境

- Python：3.12.x
- 虚拟环境：项目根目录 `.venv`
- FFmpeg：命令行可执行，或通过 `FFMPEG_PATH` 指定
- ffprobe：命令行可执行，或通过 `FFPROBE_PATH` 指定
- Node.js：20 或更高版本
- Playwright：视频号需要在 `tools/wechat-decrypt` 安装锁定依赖和 Chromium

## 安装

先安装 Python 3.12、Node.js 20 或更高版本、FFmpeg 和 ffprobe，并确保都已加入 `PATH`。在仓库根目录执行初始化脚本：

```powershell
py -3.12 .\scripts\bootstrap.py
```

macOS 或 Linux 使用：

```bash
python3.12 scripts/bootstrap.py
```

脚本会创建 `.venv`、安装锁定的 Node.js 依赖和 Playwright Chromium，并在 `.env` 不存在时从 `.env.example` 创建。已有 `.env` 永远不会被覆盖。初始化需要下载 Node.js 依赖和 Chromium，但不会调用 TikHub 或 Qwen。

开发者需要 pytest 和 ruff 时添加 `--dev`。完成 API 配置后运行无网络检查：

```powershell
py -3.12 .\scripts\bootstrap.py --check
```

如果不使用初始化脚本，必须自行完成等价步骤：创建 Python 3.12 虚拟环境，在 `tools/wechat-decrypt` 中执行 `npm ci` 和 `npx playwright install chromium`，并将 `.env.example` 复制为根目录 `.env`。

## Agent 发现

- Codex：从仓库根目录启动，通过 `.agents/skills/extract-social-video-transcript/SKILL.md` 自动发现。
- Claude Code：从仓库根目录启动，通过 `.claude/skills/extract-social-video-transcript/SKILL.md` 自动发现。
- 两个仓库级入口都引用 `extract-social-video-transcript/SKILL.md`，不复制实现或业务规则。
- Agent 未发现新 Skill 时，重新启动会话。

## 必需变量

```env
TIKHUB_API_KEY=
DASHSCOPE_API_KEY=
DASHSCOPE_ASR_WORKSPACE_ID=
```

也可以不设置 Workspace ID，改为显式设置完整的 `DASHSCOPE_ASR_BASE_URL`。

## 默认变量

```env
TIKHUB_BASE_URL=https://api.tikhub.dev
TIKHUB_TIMEOUT_SECONDS=60
TIKHUB_MAX_RETRIES=3
DASHSCOPE_ASR_REGION=cn-beijing
DASHSCOPE_ASR_MODEL=qwen3-asr-flash
DASHSCOPE_ASR_LANGUAGE=zh
TRANSCRIPT_OUTPUT_FORMAT=markdown
```

`TIKHUB_MAX_RETRIES` 当前表示包含首次请求在内的最大尝试次数，只允许 1～3。代码在未配置输出格式时仍回退为 `text`，本地归档推荐在 `.env` 中设置为 `markdown`。

## 可选工具路径

工具已加入 PATH 时保持为空。若填写，必须使用实际可执行文件的绝对路径，不能只写 `ffmpeg` 或 `node`：

```env
FFMPEG_PATH=
FFPROBE_PATH=
WECHAT_DECRYPT_NODE_PATH=
```

媒体下载硬限制当前为 500 MiB。Qwen 内联原始音频阈值为 7,500,000 字节，超过后使用 FFmpeg 按 180 秒分块。本地推荐输出 `markdown`；Markdown 只包含基础信息和清洗逐字稿，不生成“分句逐字稿”。`timestamps` 和 `srt` 只接受 ASR 返回的真实时间戳。

## 运行

```powershell
.\.venv\Scripts\python.exe .\extract-social-video-transcript\scripts\extract_transcript.py `
  --input "分享文案或链接" `
  --format markdown `
  --output .\output
```

macOS 或 Linux 使用：

```bash
./.venv/bin/python extract-social-video-transcript/scripts/extract_transcript.py \
  --input "分享文案或链接" \
  --format markdown \
  --output ./output
```

`--output` 指向已有目录或不带扩展名的新目录时，脚本自动生成 `文案前8字_YYYYMMDD_HHMMSS.md`；前 8 字只统计字母、数字和汉字，忽略空格、换行与标点。显式传入带扩展名的文件路径时保留指定名称。也可以省略 `--input`，从 stdin 传入完整分享文案；省略 `--output` 时，逐字稿写到 stdout，非敏感元数据写到 stderr。

## 安全要求

- 将真实密钥写入本地 `.env`，不得修改 `.env.example` 填入密钥。
- 日志不得输出 Bearer Token、媒体 Token、Cookie 或 `decode_key`。
- 当前版本始终清理任务临时媒体，不支持保留失败文件。
- 视频号 `decode_key` 只通过 stdin 交给本地 Node 进程；浏览器仅访问 `127.0.0.1` 资产。
- 最终逐字稿必须使用 UTF-8 保存。
