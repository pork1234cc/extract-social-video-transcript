# 配置与运行环境

## 基础环境

- Python：3.12.x
- 虚拟环境：项目根目录 `.venv`
- FFmpeg：命令行可执行，或通过 `FFMPEG_PATH` 指定
- ffprobe：命令行可执行，或通过 `FFPROBE_PATH` 指定

## 必需变量

```env
TIKHUB_API_KEY=
DASHSCOPE_API_KEY=
```

## 默认变量

```env
TIKHUB_BASE_URL=https://api.tikhub.dev
TIKHUB_TIMEOUT_SECONDS=60
TIKHUB_MAX_RETRIES=3
FFMPEG_PATH=ffmpeg
FFPROBE_PATH=ffprobe
TRANSCRIPT_OUTPUT_FORMAT=text
KEEP_FAILED_MEDIA=false
```

## 待确认变量

以下变量在业务值确认前保持为空，运行入口应给出明确提示或采用代码中经过确认的默认值：

```env
DASHSCOPE_ASR_MODEL=
MAX_MEDIA_SIZE_MB=
MAX_VIDEO_DURATION_SECONDS=
```

## 安全要求

- 将真实密钥写入本地 `.env`，不得修改 `.env.example` 填入密钥。
- 日志不得输出 Bearer Token、媒体 Token、Cookie 或 `decode_key`。
- `KEEP_FAILED_MEDIA=true` 只能由用户显式开启，并提示失败媒体可能包含敏感内容。
- 最终逐字稿必须使用 UTF-8 保存。
