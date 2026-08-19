# 项目文件结构地图

> 最后更新：2026-08-18

## 目录结构

```text
E:\8-口播文案提取SKILL\
├── .agents\skills\extract-social-video-transcript\
│   └── SKILL.md                 # Codex 仓库级发现入口
├── .claude\skills\extract-social-video-transcript\
│   └── SKILL.md                 # Claude Code 仓库级发现入口
├── .venv\
├── scripts\
│   └── bootstrap.py             # 跨平台本地环境初始化与检查
├── extract-social-video-transcript\
│   ├── SKILL.md
│   ├── agents\
│   │   └── openai.yaml
│   ├── references\
│   │   ├── configuration.md
│   │   └── tikhub-api.md
│   ├── tools\wechat-decrypt\
│   │   ├── bridge.mjs
│   │   ├── worker.html
│   │   ├── package.json
│   │   ├── package-lock.json
│   │   └── vendor\
│   │       ├── LICENSE
│   │       ├── wasm_video_decode.js
│   │       └── wasm_video_decode.wasm
│   └── scripts\
│       ├── extract_transcript.py
│       └── spoken_transcript\
│           ├── __init__.py
│           ├── errors.py
│           ├── feishu.py
│           ├── input_parser.py
│           ├── models.py
│           ├── workflow.py
│           ├── providers\
│           │   ├── __init__.py
│           │   ├── base.py
│           │   └── tikhub.py
│           ├── media\
│           │   ├── __init__.py
│           │   ├── audio_extractor.py
│           │   ├── downloader.py
│           │   └── wechat_decryptor.py
│           └── transcription\
│               ├── __init__.py
│               ├── formatter.py
│               └── qwen.py
├── tests\
│   ├── fixtures\
│   ├── integration\
│   └── unit\
│       ├── test_bootstrap.py
│       └── test_*.py
├── .env.example
├── .gitignore
├── AGENTS.md
├── CLAUDE.md
├── CLAUDE_NOTES.md
├── PROJECT_MAP.md
├── README.md
└── pyproject.toml
```

## 关键文件说明

| 文件/目录 | 用途 | 状态 |
| --- | --- | --- |
| `.agents/skills/extract-social-video-transcript/` | Codex 仓库级 Skill 发现入口 | 已创建，引用核心 Skill |
| `.claude/skills/extract-social-video-transcript/` | Claude Code 仓库级 Skill 发现入口 | 已创建，引用核心 Skill |
| `scripts/bootstrap.py` | 创建本地环境、安装视频号依赖、生成 `.env` 和无网络检查 | 已实现，单元测试通过 |
| `README.md` | 面向用户的克隆、安装、配置和使用说明 | 已创建 |
| `extract-social-video-transcript/SKILL.md` | Skill 触发条件与执行流程 | 已创建 |
| `extract-social-video-transcript/scripts/extract_transcript.py` | 命令行入口与本地输出自动命名 | 已实现 |
| `spoken_transcript/workflow.py` | 三平台统一临时文件流水线 | 已实现 |
| `spoken_transcript/providers/tikhub.py` | 三平台 TikHub 解析 | 已实现，模拟响应已测试 |
| `spoken_transcript/media/wechat_decryptor.py` | 视频号本地解密 | 已实现，真实本地样本已验证 |
| `tools/wechat-decrypt/` | Node + Playwright + WASM 密钥流桥接 | 已实现 |
| `spoken_transcript/media/audio_extractor.py` | FFmpeg 音频提取与 ffprobe | 已实现 |
| `spoken_transcript/transcription/qwen.py` | Qwen ASR 与 180 秒分块 | 已实现，模拟响应已测试 |
| `spoken_transcript/transcription/formatter.py` | 纯文本、清洗逐字稿 Markdown、真实时间戳和 SRT 格式化 | 已实现 |
| `spoken_transcript/feishu.py` | 飞书自建应用鉴权、字段同步和多维表格记录写入 | 已实现，模拟响应已测试 |
| `tests/unit/` | 无付费调用的单元与可选 WASM 向量测试 | 81 通过，1 默认跳过 |
| `tests/integration/` | 三平台在线 API 与 ASR 验收 | 抖音、视频号已通过，小红书待授权 |

## 禁止修改或提交

- `.venv/`：本地自动生成的虚拟环境。
- `.env`：本地 API 密钥和敏感配置。
- `node_modules/`：本地 Node 依赖；通过 `npm ci` 重建。
- `__pycache__/`、`.pytest_cache/`、`.ruff_cache/`：自动生成缓存。
- 任务临时视频、音频、Token 和解密密钥。

## 变更历史

| 日期 | 变更内容 |
| --- | --- |
| 2026-08-18 | 创建 Python 3.12 虚拟环境、标准 Skill 入口和三平台模块骨架 |
| 2026-08-18 | 完成 TikHub、下载、视频号本地解密、FFmpeg、Qwen、工作流和 CLI；真实视频号样本通过验证 |
| 2026-08-18 | 新增本地 Markdown 归档格式；抖音在线样本完成 TikHub、下载、FFmpeg 和 Qwen ASR 端到端验收 |
| 2026-08-18 | Markdown 改为始终输出无时间戳分句；视频号在线样本完成 TikHub、解密、FFmpeg 和 Qwen ASR 端到端验收 |
| 2026-08-18 | 输出目录模式改为使用逐字稿前 8 个有效文字与采集时间自动命名 Markdown |
| 2026-08-18 | 根据确认要求移除 Markdown 分句逐字稿，只保留基础信息和清洗逐字稿 |
| 2026-08-18 | 新增 Codex/Claude Code 仓库级发现入口、跨平台初始化脚本和完整 README |
| 2026-08-18 | 从公开仓库移除内部设计文档，并清理所有引用 |
| 2026-08-18 | 新增显式 `--feishu` 多维表格写入、缺失字段自动创建和字段类型冲突保护 |
| 2026-08-19 | 飞书写入改为每次提取默认执行，新增 `--no-feishu` 单次关闭开关并保留旧参数兼容 |
