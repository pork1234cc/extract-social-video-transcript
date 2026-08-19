---
name: extract-social-video-transcript
description: 从抖音、视频号和小红书视频笔记中提取口播逐字稿，可输出 Markdown、纯文本、时间戳或 SRT；提取后默认按字段写入飞书多维表格并自动创建缺失字段。用户要求解析社交平台视频、提取或归档口播文案、生成逐字稿，或将提取结果同步到飞书多维表格时使用。
---

# 三平台口播逐字稿提取

将抖音、视频号或小红书视频笔记转换为逐字稿。默认使用 TikHub 解析媒体，使用本地临时目录处理媒体，并在任务结束后清理。

## 执行流程

1. 从用户输入中提取分享链接并识别平台。
2. 检查 TikHub、Qwen Workspace、FFmpeg、Node.js 和视频号 Playwright 运行时；仓库环境未初始化时读取 `references/configuration.md`。
3. 调用 `scripts/extract_transcript.py` 执行解析、媒体处理和识别。
4. 返回逐字稿、平台、作品 ID、标题和作者等非敏感信息。
5. 默认将结果按字段写入已配置的飞书多维表格；用户明确要求不写飞书时才使用 `--no-feishu`。
6. 无论成功或失败，清理临时视频、音频、Token 和解密密钥。

## 平台规则

- 抖音：优先调用 TikHub App V3 分享链接接口，不默认请求高画质地址。
- 视频号：确保媒体 URL、URL Token 和 `decode_key` 来自同一次响应；本地解密通过验证后再提取音频。
- 小红书：只处理视频笔记；图文笔记应明确返回不支持，不继续调用额外付费接口。

## 视频号解密

使用 `isaac64-xor-first-128k` 方案：Python 通过 stdin 将字符串 `decode_key` 传给本地 Node 桥接，Playwright 在禁止外网的本地页面中加载随 Skill 分发的 WASM，生成并反转 131072 字节 ISAAC64 密钥流。媒体前 128 KiB 在 Python 中逐字节 XOR，其余字节原样复制；媒体本体不进入浏览器。解密后同时检查 `ftyp` 和 `ffprobe`，验证失败时停止处理。

## 运行入口

在完整仓库中使用时，从仓库根目录启动 Codex 或 Claude Code。Codex 通过 `.agents/skills/` 发现本 Skill，Claude Code 通过 `.claude/skills/` 发现本 Skill；两个入口均引用此处的核心说明和实现。

首次使用先在仓库根目录初始化，再填写 `.env`：

```powershell
py -3.12 .\scripts\bootstrap.py
py -3.12 .\scripts\bootstrap.py --check
```

CLI 从仓库根目录运行：

```powershell
.\.venv\Scripts\python.exe .\extract-social-video-transcript\scripts\extract_transcript.py --input "分享文案或链接" --format markdown --output .\output
```

保存到本地时优先使用 `--format markdown` 并让 `--output` 指向目录。脚本将清洗逐字稿前 8 个字母、数字或汉字与采集时间组合为 `文案前8字_YYYYMMDD_HHMMSS.md`；空格、换行和标点不计数。显式传入 `.md` 文件路径时保留指定名称。Markdown 只保留基础信息和清洗逐字稿，不要生成分句逐字稿。需要 SRT 时使用 `--format srt`，且只有 Qwen 响应包含真实时间戳时才能生成。完整安装、macOS/Linux 命令与环境变量见 `references/configuration.md`。

默认命令会同时写入飞书多维表格：

```powershell
.\.venv\Scripts\python.exe .\extract-social-video-transcript\scripts\extract_transcript.py --input "分享文案或链接" --format markdown --output .\output
```

飞书配置、应用权限和固定字段类型见 `references/configuration.md`。写入前检查字段并自动创建缺失字段；同名字段类型不兼容时停止写入，不修改已有字段。用户明确要求单次只保留本地结果时传入 `--no-feishu`，此时不得读取飞书配置或产生飞书写入。

实现或排错 TikHub 字段映射时读取 `references/tikhub-api.md`；配置环境、依赖和限制时读取 `references/configuration.md`。

## 输出要求

- 保存到本地时默认输出 UTF-8 Markdown，只包含基础信息表和清洗逐字稿，不要添加分句逐字稿章节。
- 输出目录模式必须使用脚本生成的 `文案前8字_YYYYMMDD_HHMMSS.md` 文件名，不自行改回平台 ID 等不直观名称。
- 只有用户明确要求纯文本时才使用 `--format text`。
- 用户要求时间戳时，输出分段时间戳，不伪造 ASR 未返回的时间信息。
- 默认写入飞书；只有用户明确要求不写飞书时才传入 `--no-feishu`。飞书失败不得删除已保存的本地逐字稿。
- 不在输出或日志中暴露 API Token、媒体 Token、Cookie、临时媒体 URL 或 `decode_key`。
- 不在输出或日志中暴露飞书 App Secret 或 `tenant_access_token`。

## 失败处理

- 区分输入错误、内容不可用、供应商错误、下载错误、解密错误、音频提取错误和 ASR 错误。
- 飞书配置、鉴权、字段类型和记录写入错误应单独报告，且不得回显凭据。
- 仅对超时、429、5xx 和明确的临时上游错误有限重试。
- 不对私密、删除、图文笔记、参数错误等永久失败重复调用付费接口。
- 脚本或依赖尚不可用时明确报告缺失项，不静默降级或伪造逐字稿。
- 在线端到端运行会调用 TikHub 和 Qwen 并可能产生费用；测试默认全部使用模拟响应。
