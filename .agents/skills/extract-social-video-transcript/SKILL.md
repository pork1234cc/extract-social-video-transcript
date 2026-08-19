---
name: extract-social-video-transcript
description: 从抖音、视频号和小红书视频笔记中提取口播逐字稿，可输出 Markdown、纯文本、时间戳或 SRT；提取后默认按字段写入飞书多维表格并自动创建缺失字段。用户要求解析社交平台视频、提取或归档口播文案、生成逐字稿，或将提取结果同步到飞书多维表格时使用。
---

# 仓库级入口

1. 读取 `../../../extract-social-video-transcript/SKILL.md` 并严格遵循其中的完整流程。
2. 将核心 Skill 中的相对路径按 `extract-social-video-transcript/` 目录解析。
3. 首次运行或环境检查失败时，读取根目录 `README.md` 和核心 Skill 的 `references/configuration.md`。
4. 在线调用 TikHub 或 Qwen 前确认用户确实要求处理真实链接；不得在测试或环境检查时产生付费调用。
