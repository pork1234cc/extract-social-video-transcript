---
name: extract-social-video-transcript
description: 从抖音、视频号和小红书视频笔记的分享文案或链接中提取口播逐字稿。用户要求解析社交平台视频、提取口播文案、生成逐字稿、Markdown 或 SRT 时使用。
---

# 仓库级入口

1. 读取 `../../../extract-social-video-transcript/SKILL.md` 并严格遵循其中的完整流程。
2. 将核心 Skill 中的相对路径按 `extract-social-video-transcript/` 目录解析。
3. 首次运行或环境检查失败时，读取根目录 `README.md` 和核心 Skill 的 `references/configuration.md`。
4. 在线调用 TikHub 或 Qwen 前确认用户确实要求处理真实链接；不得在测试或环境检查时产生付费调用。
