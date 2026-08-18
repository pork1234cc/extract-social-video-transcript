# 项目协作说明

## 语言与入口

- 所有回复、解释和摘要使用中文；代码注释和文档字符串使用中文。
- 用户要求提取抖音、视频号或小红书视频口播逐字稿时，使用仓库级 `extract-social-video-transcript` Skill。
- 核心 Skill 位于 `extract-social-video-transcript/SKILL.md`，业务脚本位于 `extract-social-video-transcript/scripts/`。

## 环境与安全

- 首次使用先按根目录 `README.md` 完成初始化，并将 `.env.example` 复制为 `.env` 后填写密钥。
- 不输出或提交 API Token、媒体 Token、Cookie、临时媒体 URL 和视频号解密密钥。
- 在线端到端运行会调用 TikHub 和 Qwen，可能产生费用；只有用户明确要求提取真实链接时才执行。

## 修改与验证

- 修改模块前先读取核心 `SKILL.md` 和对应的 `references/` 参考文档。
- Bug 修复先添加可复现测试，再修改实现。
- 每修改一个模块，立即运行相关 pytest 和 ruff；发布前运行完整测试和 Skill 校验。
- 不修改或提交 `.env`、`.venv/`、`node_modules/`、缓存、输出文件或临时媒体。
