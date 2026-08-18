# 项目文件结构地图

> 最后更新：2026-08-18

## 目录结构

```text
E:\8-口播文案提取SKILL\
├── .venv\
├── extract-social-video-transcript\
│   ├── SKILL.md
│   ├── agents\
│   │   └── openai.yaml
│   ├── references\
│   │   ├── configuration.md
│   │   └── tikhub-api.md
│   └── scripts\
│       ├── extract_transcript.py
│       └── spoken_transcript\
│           ├── __init__.py
│           ├── errors.py
│           ├── input_parser.py
│           ├── models.py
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
│       └── test_scaffold.py
├── docs\
│   └── DESIGN.md
├── .env.example
├── .gitignore
├── CLAUDE.md
├── CLAUDE_NOTES.md
├── PROJECT_MAP.md
└── pyproject.toml
```

## 关键文件说明

| 文件/目录 | 用途 | 状态 |
| --- | --- | --- |
| `extract-social-video-transcript/SKILL.md` | Skill 触发条件与执行流程 | 已创建 |
| `extract-social-video-transcript/scripts/extract_transcript.py` | 命令行入口 | 骨架完成 |
| `spoken_transcript/providers/tikhub.py` | 三平台 TikHub 解析 | 待开发 |
| `spoken_transcript/media/wechat_decryptor.py` | 视频号本地解密 | 待开发 |
| `spoken_transcript/media/audio_extractor.py` | FFmpeg 音频提取 | 待开发 |
| `spoken_transcript/transcription/qwen.py` | Qwen ASR | 待开发 |
| `tests/unit/` | 单元测试 | 骨架完成 |
| `tests/integration/` | 真实 API 与媒体流程测试 | 待开发 |
| `docs/DESIGN.md` | 已确认设计与待确认事项 | 已创建 |

## 禁止修改或提交

- `.venv/`：本地自动生成的虚拟环境。
- `.env`：本地 API 密钥和敏感配置。
- `__pycache__/`、`.pytest_cache/`、`.ruff_cache/`：自动生成缓存。
- 任务临时视频、音频、Token 和解密密钥。

## 变更历史

| 日期 | 变更内容 |
| --- | --- |
| 2026-08-18 | 创建 Python 3.12 虚拟环境、标准 Skill 入口和三平台模块骨架 |
