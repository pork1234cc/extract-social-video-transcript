# 项目备忘录

项目名：三平台口播逐字稿提取 Skill  
技术栈：Python 3.12、TikHub、FFmpeg、Qwen ASR、Node.js、Playwright、WASM、Codex Skill
当前阶段：DEBUG / 在线验收

## 约定

- 回复与代码注释使用中文。
- Python 命名采用 `snake_case`，公共接口使用类型注解。
- 测试框架采用 pytest。
- Git 提交遵循 Conventional Commits。
- TikHub 是首版默认媒体解析 Provider。
- Skill 可分发目录为 `extract-social-video-transcript/`。

## 阶段进度

- [x] DESIGN：三平台、TikHub、视频号解密和媒体处理方案已记录。
- [x] SCAFFOLD：Python 3.12 虚拟环境、Skill 入口和目录骨架已创建。
- [x] DEV：三平台解析、媒体处理、Qwen ASR、工作流和 CLI 已实现。
- [x] DEBUG：64 个测试通过；1 个浏览器/WASM 向量测试默认跳过但已显式运行通过；真实视频号样本已通过 `ftyp` 和 ffprobe；抖音、视频号在线样本已完成端到端 ASR。
- [ ] RELEASE：安装与发布待执行。

## 高频问题记录

| 问题 | 改进措施 |
| --- | --- |

## 关键决策

- Qwen 使用 `qwen3-asr-flash` 非流式兼容接口，原始音频超过 7,500,000 字节时按 180 秒分块。
- 媒体下载上限为 500 MiB；默认纯文本，只有真实 ASR 时间戳才能输出 timestamps/SRT。
- TikHub 是唯一默认 Provider，不启用 GetOneAPI；失败媒体始终清理。
- 视频号通过本地 Node + Playwright + WASM 生成 ISAAC64 密钥流，媒体 XOR 在 Python 完成。
- 本地归档优先使用 Markdown，包含稳定媒体元数据、清洗逐字稿和无时间戳分句；有真实 ASR 分段时沿用文本边界，否则按标点和长度切分，禁止推算时间。

## 未解决事项

- 小红书仍需要用户明确授权可能产生费用的在线样本端到端验收。
- 三平台在线验收完成后再执行发布检查。
