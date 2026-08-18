---
name: extract-social-video-transcript
description: 从抖音、视频号和小红书视频笔记的分享文案或链接中提取口播逐字稿。用于识别平台、通过 TikHub 解析媒体、下载或解密视频号媒体、使用 FFmpeg 提取音频，并调用 Qwen ASR 输出适合本地归档的 Markdown、纯文本或时间戳逐字稿。
---

# 三平台口播逐字稿提取

将抖音、视频号或小红书视频笔记转换为逐字稿。默认使用 TikHub 解析媒体，使用本地临时目录处理媒体，并在任务结束后清理。

## 执行流程

1. 从用户输入中提取分享链接并识别平台。
2. 检查 TikHub、Qwen Workspace、FFmpeg、Node.js 和视频号 Playwright 运行时。
3. 调用 `scripts/extract_transcript.py` 执行解析、媒体处理和识别。
4. 返回逐字稿、平台、作品 ID、标题和作者等非敏感信息。
5. 无论成功或失败，清理临时视频、音频、Token 和解密密钥。

## 平台规则

- 抖音：优先调用 TikHub App V3 分享链接接口，不默认请求高画质地址。
- 视频号：确保媒体 URL、URL Token 和 `decode_key` 来自同一次响应；本地解密通过验证后再提取音频。
- 小红书：只处理视频笔记；图文笔记应明确返回不支持，不继续调用额外付费接口。

## 视频号解密

使用 `isaac64-xor-first-128k` 方案：Python 通过 stdin 将字符串 `decode_key` 传给本地 Node 桥接，Playwright 在禁止外网的本地页面中加载随 Skill 分发的 WASM，生成并反转 131072 字节 ISAAC64 密钥流。媒体前 128 KiB 在 Python 中逐字节 XOR，其余字节原样复制；媒体本体不进入浏览器。解密后同时检查 `ftyp` 和 `ffprobe`，验证失败时停止处理。

## 运行入口

```powershell
python scripts/extract_transcript.py --input "分享文案或链接" --format markdown --output transcript.md
```

保存到本地时优先使用 `--format markdown` 和 `.md` 扩展名；Markdown 始终包含无时间戳的分句逐字稿，有真实 ASR 分段时沿用其文本边界，否则按标点和长度切分。需要 SRT 时使用 `--format srt`，且只有 Qwen 响应包含真实时间戳时才能生成。首次处理视频号前，在 `tools/wechat-decrypt` 中执行 `npm ci` 和 `npx playwright install chromium`。完整安装与环境变量见 `references/configuration.md`。

实现或排错 TikHub 字段映射时读取 `references/tikhub-api.md`；配置环境、依赖和限制时读取 `references/configuration.md`。

## 输出要求

- 保存到本地时默认输出 UTF-8 Markdown，包含基础信息表、清洗逐字稿和无时间戳分句逐字稿。
- 只有用户明确要求纯文本时才使用 `--format text`。
- 用户要求时间戳时，输出分段时间戳，不伪造 ASR 未返回的时间信息。
- 不在输出或日志中暴露 API Token、媒体 Token、Cookie、临时媒体 URL 或 `decode_key`。

## 失败处理

- 区分输入错误、内容不可用、供应商错误、下载错误、解密错误、音频提取错误和 ASR 错误。
- 仅对超时、429、5xx 和明确的临时上游错误有限重试。
- 不对私密、删除、图文笔记、参数错误等永久失败重复调用付费接口。
- 脚本或依赖尚不可用时明确报告缺失项，不静默降级或伪造逐字稿。
- 在线端到端运行会调用 TikHub 和 Qwen 并可能产生费用；测试默认全部使用模拟响应。
