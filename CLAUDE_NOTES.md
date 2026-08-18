# 项目备忘录

项目名：三平台口播逐字稿提取 Skill  
技术栈：Python 3.12、TikHub、FFmpeg、Qwen ASR、Codex Skill  
当前阶段：DEV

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
- [ ] DEV：核心功能待实现。
- [ ] DEBUG：单元测试和真实样本验证待执行。
- [ ] RELEASE：安装与发布待执行。

## 高频问题记录

| 问题 | 改进措施 |
| --- | --- |

## 未解决事项

- Qwen ASR 采用批量文件识别还是实时流式识别。
- 单个视频允许的最大时长和最大媒体大小。
- 首版是否同时输出纯文本和时间戳分段。
- 是否启用 GetOneAPI 作为视频号备用 Provider。
- 调试模式是否允许保留失败媒体及最长保留时间。
