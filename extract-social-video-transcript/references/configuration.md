# 配置与运行环境

## 基础环境

- Python：3.12.x
- 虚拟环境：项目根目录 `.venv`
- FFmpeg：命令行可执行，或通过 `FFMPEG_PATH` 指定
- ffprobe：命令行可执行，或通过 `FFPROBE_PATH` 指定
- Node.js：20 或更高版本
- Playwright：视频号需要在 `tools/wechat-decrypt` 安装锁定依赖和 Chromium

## 安装

在仓库根目录执行：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install pytest==9.1.1 ruff==0.16.3
Set-Location .\extract-social-video-transcript\tools\wechat-decrypt
npm ci
npx playwright install chromium
```

回到仓库根目录后可运行 `python extract-social-video-transcript/scripts/extract_transcript.py --help`。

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

媒体下载硬限制当前为 500 MiB。Qwen 内联原始音频阈值为 7,500,000 字节，超过后使用 FFmpeg 按 180 秒分块。本地推荐输出 `markdown`；Markdown 始终包含无时间戳的“分句逐字稿”，优先沿用 ASR 分段文本边界，无分段时按标点和最多 48 个字符切分。`timestamps` 和 `srt` 只接受 ASR 返回的真实时间戳。

## 运行

```powershell
.\.venv\Scripts\python.exe .\extract-social-video-transcript\scripts\extract_transcript.py `
  --input "分享文案或链接" `
  --format markdown `
  --output .\output\transcript.md
```

也可以省略 `--input`，从 stdin 传入完整分享文案。省略 `--output` 时，逐字稿写到 stdout，非敏感元数据写到 stderr。

## 安全要求

- 将真实密钥写入本地 `.env`，不得修改 `.env.example` 填入密钥。
- 日志不得输出 Bearer Token、媒体 Token、Cookie 或 `decode_key`。
- 当前版本始终清理任务临时媒体，不支持保留失败文件。
- 视频号 `decode_key` 只通过 stdin 交给本地 Node 进程；浏览器仅访问 `127.0.0.1` 资产。
- 最终逐字稿必须使用 UTF-8 保存。
