# 项目备忘录

项目名：三平台口播逐字稿提取 Skill  
技术栈：Python 3.12、TikHub、FFmpeg、Qwen ASR、Node.js、Playwright、WASM、Codex Skill
当前阶段：RELEASE / 发布准备

## 约定

- 回复与代码注释使用中文。
- Python 命名采用 `snake_case`，公共接口使用类型注解。
- 测试框架采用 pytest。
- Git 提交遵循 Conventional Commits。
- TikHub 是首版默认媒体解析 Provider。
- Skill 可分发目录为 `extract-social-video-transcript/`。

## 阶段进度

- [x] DESIGN：三平台、TikHub、视频号解密和媒体处理决策已固化到核心 Skill、参考文档和项目备忘录。
- [x] SCAFFOLD：Python 3.12 虚拟环境、Skill 入口和目录骨架已创建。
- [x] DEV：三平台解析、媒体处理、Qwen ASR、工作流和 CLI 已实现。
- [x] DEBUG：71 个测试通过；1 个浏览器/WASM 向量测试默认跳过但已显式运行通过；真实视频号样本已通过 `ftyp` 和 ffprobe；抖音、视频号、小红书在线样本已完成端到端 ASR；小红书 App V2 真实响应结构已加入回归测试。
- [ ] RELEASE：仓库级安装说明、双 Agent 发现入口、初始化脚本和三平台在线验收已完成；最终发布检查与正式发布待执行。

## 高频问题记录

| 问题 | 改进措施 |
| --- | --- |
| 将“不要时间戳”误解为仍需无时间戳分句逐字稿 | 用户确认输出要求时同时对齐章节结构；Markdown 默认只保留清洗逐字稿，不自行增加分句章节 |
| 将“用户从仓库安装”误解为 Codex 与 Claude Code 必须同时安装和统一发现 | 按实际交付场景判断：用户克隆同一仓库后只使用其中一种 Agent；重点验证仓库自包含、单端可读和配置运行流程，不强求双端统一安装器 |
| 发布提交包含了不应提交的内部设计文档变更 | 提交前单独列出文档文件并确认公开范围；内部设计文件默认不纳入发布提交 |
| 将小红书脚本的“仅支持视频笔记”报错直接判定为用户链接是图文笔记 | 用户确认是视频时先核验 TikHub 原始字段与字段映射；区分真实图文类型和视频字段识别失败，不凭报错文案下结论 |

## 关键决策

- Qwen 使用 `qwen3-asr-flash` 非流式兼容接口，原始音频超过 7,500,000 字节时按 180 秒分块。
- 媒体下载上限为 500 MiB；默认纯文本，只有真实 ASR 时间戳才能输出 timestamps/SRT。
- TikHub 是唯一默认 Provider，不启用 GetOneAPI；失败媒体始终清理。
- 视频号通过本地 Node + Playwright + WASM 生成 ISAAC64 密钥流，媒体 XOR 在 Python 完成。
- 小红书 App V2 兼容 `data.data[]` 列表结构，播放流按默认 H.264、首个 H.264、默认 H.265、首个 H.265 的顺序选择，并保留旧版字段回退。
- 本地归档优先使用 Markdown，只包含稳定媒体元数据和清洗逐字稿，不输出分句逐字稿；显式 timestamps/SRT 仍只允许真实时间戳。
- `--output` 指向目录时，使用清洗逐字稿前 8 个有效文字与采集时间自动命名；显式文件路径和 stdout 行为保持兼容。
- 仓库分发只维护一份 `extract-social-video-transcript/` 核心 Skill；Codex 与 Claude Code 使用各自的仓库级薄入口引用它。
- `scripts/bootstrap.py` 负责创建本地环境、安装视频号依赖和生成 `.env`，但不安装系统级工具、不覆盖已有 `.env`、不调用付费业务 API。
- `docs/DESIGN.md` 属于内部设计材料，不纳入公开仓库；发布说明只引用核心 Skill 和 `references/`。

## 未解决事项

- 执行最终发布检查和仓库发布。
