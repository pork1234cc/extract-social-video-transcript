# CLAUDE.md

## 语言规则

- 所有回复、解释、方案和摘要使用中文。
- 代码注释和文档字符串使用中文。
- 变量名、函数名、类名和文件名使用英文编程惯例。

## Project Overview

`extract-social-video-transcript` 将抖音、视频号和小红书视频笔记转换为口播逐字稿。TikHub 负责媒体解析，FFmpeg 负责音频提取，Qwen ASR 负责语音识别；视频号额外进行本地解密。

## Tech Stack

- Python 3.12
- TikHub API
- FFmpeg / ffprobe
- Qwen ASR / DashScope
- pytest、ruff

## Architecture

```text
输入解析 → 平台识别 → TikHub Resolver → 媒体下载
                                      → 视频号本地解密
                                      → FFmpeg 提取音频
                                      → Qwen ASR
                                      → 逐字稿格式化与清理
```

## Key Conventions

- 三个平台响应先转换成统一媒体模型，下游不得依赖 TikHub 原始 JSON 路径。
- 视频号 URL、URL Token 和 `decode_key` 必须来自同一次响应。
- 视频号解密采用 `isaac64-xor-first-128k`，通过 `ftyp` 和 `ffprobe` 验证后再处理。
- 只对网络超时、429、5xx 和明确的临时上游错误有限重试。
- 每修改一个模块，立即运行对应 lint 和测试。
- Bug 修复先添加可复现测试，再修改实现。

## Security Rules

- 不记录 API Token、媒体 Token、Cookie、临时媒体 URL 或解密密钥。
- 下载仅允许 HTTPS，并阻止重定向到本机或内网地址。
- 临时媒体按任务隔离，无论成功或失败都必须清理。
- 不绕过私密、删除、地区限制或登录授权。

## Commands

```powershell
# 激活环境
.\.venv\Scripts\Activate.ps1

# 验证 Python
.\.venv\Scripts\python.exe --version

# Skill 校验
D:\python12\python.exe -X utf8 C:\Users\Administrator\.codex\skills\.system\skill-creator\scripts\quick_validate.py .\extract-social-video-transcript

# 依赖安装完成后运行
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```

## 提交规范

使用 `feat:`、`fix:`、`refactor:`、`docs:`、`test:`、`chore:`。

## Reference

- 项目目录树：`PROJECT_MAP.md`
- 设计文档：`docs/DESIGN.md`
- Skill 入口：`extract-social-video-transcript/SKILL.md`
