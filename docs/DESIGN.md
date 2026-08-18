# 抖音、视频号、小红书逐字稿提取 Skill 设计方案

> 日期：2026-08-17  
> 状态：关键链路已实施（2026-08-18），待三平台在线样本验收
> 主要 API：TikHub  
> 支持平台：抖音、视频号、小红书视频笔记

## 1. 目标

输入抖音、视频号或小红书的分享文案/链接，自动识别平台，通过 TikHub 获取媒体信息，提取音频并调用 Qwen ASR 生成逐字稿。

已确认决策：

- 首版同时支持抖音、视频号、小红书三个平台。
- TikHub 作为主要媒体解析 API，原因是接口覆盖完整、文档清晰且当前费用更低。
- 视频号保留专用解密环节；抖音和小红书使用普通媒体下载流程。
- 视频号采用本地 ISAAC64 密钥流加前 128 KiB XOR 解密，不调用在线解密网站。
- 首版允许任务期间使用临时媒体文件，任务结束必须清理。
- 完整视频不落盘作为后续优化，不阻塞首版。
- Qwen ASR 使用 `qwen3-asr-flash` OpenAI 兼容模式，超过内联限制时按 180 秒切分 WAV。
- 单次媒体下载默认最多 500 MiB；ASR 分块规避单次 5 分钟/10 MB 限制。
- 本地归档支持包含基础信息表的 Markdown；CLI 保留纯文本默认值以兼容已有调用。
- Markdown 只输出基础信息和清洗逐字稿，不附加分句逐字稿；timestamps/SRT 仍只接受真实时间戳。
- CLI 接收输出目录时，使用清洗逐字稿前 8 个字母、数字或汉字加采集时间自动命名，例如 `从今天开始我将用_20260818_164354.md`；显式文件路径保持不变。
- 首版不保留失败媒体，也不启用 GetOneAPI 备用 Provider。
- 仓库分发保留一份 `extract-social-video-transcript/` 核心 Skill；Codex 和 Claude Code 分别通过 `.agents/skills/`、`.claude/skills/` 中的薄入口自动发现，不复制业务实现。
- 根目录 `scripts/bootstrap.py` 统一检查系统依赖、创建虚拟环境、安装视频号 Node/Chromium 依赖并安全创建 `.env`；初始化和环境检查不得调用付费业务 API。

## 2. 功能边界

首版支持：

- 接收单个平台分享链接或包含链接的分享文案。
- 自动识别抖音、视频号和小红书。
- 获取标题、作者、平台作品 ID、视频地址等必要元数据。
- 下载视频、提取音频并生成逐字稿。
- 视频号媒体自动解密。
- 输出纯文本或 Markdown 逐字稿，并预留时间戳分段结构。
- 完成或失败后清理临时视频、音频和敏感密钥。

首版不支持：

- 小红书纯图文笔记的 OCR 或图片文字提取。
- 评论、弹幕、互动数据、用户主页作品批量采集。
- 原画质视频归档。
- 绕过私密、删除、地区限制或需要登录授权的内容。
- 保证完全不传输视频数据；ASR 必须获得音频数据。

## 3. 两种方案

### 方案 A：统一临时文件流水线

- 核心思路：三个平台统一解析、下载和提取音频，只有视频号在下载后增加解密步骤。
- 优点：
  - 稳定性高，兼容需要 seek 或 `moov` 位于文件尾部的 MP4。
  - 三个平台共用下载、FFmpeg、ASR、清理和错误处理模块。
- 缺点：任务运行期间需要占用磁盘空间。
- 适合场景：首版、普通桌面环境、强调成功率和可排错性。

### 方案 B：平台差异化流式流水线

- 核心思路：抖音和小红书优先将远程媒体流交给 FFmpeg，视频号通过本地 Range 解密代理向 FFmpeg 提供解密后的字节流。
- 优点：
  - 减少完整视频落盘和磁盘占用。
  - 保留 FFmpeg 的 Range 和 seek 能力。
- 缺点：需处理上游 Range、重定向、过期 URL、解密区间和 FFmpeg 兼容问题，开发与测试成本明显更高。
- 适合场景：第二阶段优化、并发任务、磁盘受限或明确禁止完整视频落盘的环境。

推荐方案 A。先建立三个平台稳定的端到端基线，再将方案 B 作为可配置的 `streaming` 模式实现。

## 4. 总体流程

```text
分享文案或链接
  → 提取并规范化 URL
  → 识别平台
  → TikHubPlatformResolver
      ├─ DouyinResolver
      ├─ WeChatChannelsResolver
      └─ XiaohongshuResolver
  → 统一 MediaDescriptor
  → 下载媒体
  → 视频号按需解密
  → FFmpeg 提取 16kHz 单声道音频
  → Qwen ASR
  → 规范化逐字稿
  → 清理临时媒体和敏感数据
```

## 5. TikHub 接入策略

### 5.1 公共配置

```env
TIKHUB_API_KEY=...
TIKHUB_BASE_URL=https://api.tikhub.dev
TIKHUB_TIMEOUT_SECONDS=60
TIKHUB_MAX_RETRIES=3
MEDIA_PROVIDER_ORDER=tikhub
```

- 中国大陆环境默认使用 `https://api.tikhub.dev`。
- 使用 `Authorization: Bearer <token>` 请求头鉴权。
- 同时检查 HTTP 状态和响应体业务字段 `code`。
- 保存 `request_id` 用于错误排查和计费核对。
- 首版不默认调用高画质接口，避免为 ASR 支付不必要费用。

### 5.2 抖音

首选接口：

```http
GET /api/v1/douyin/app/v3/fetch_one_video_by_share_url
    ?share_url=...
```

处理规则：

1. 从完整分享文案中提取抖音 URL。
2. 使用 App V3 分享链接接口获取作品详情和播放地址。
3. App V3 发生明确的临时供应商错误时，才降级到 Web 分享链接接口。
4. 仅为逐字稿提取时不调用 `$0.005/次` 的高画质播放地址接口。
5. 下载地址失效时重新解析，不长期缓存带时效性的媒体 URL。

### 5.3 视频号

首选接口：

```http
POST /api/v1/wechat_channels/v2/fetch_video_detail
Content-Type: application/json

{
  "share_url": "https://weixin.qq.com/sph/...",
  "raw": false
}
```

重点字段：

```text
data.id
data.media.url
data.media.url_token
data.media.full_url
data.media.decode_key
```

处理规则：

1. 优先使用 `full_url`；若为空，再按接口规则组合 `url` 和 `url_token`。
2. 媒体 URL、URL Token 和 `decode_key` 必须来自同一次 API 响应。
3. 下载得到的是加密视频，HTTP 200/206 不代表能直接播放。
4. 使用对应 `decode_key` 解密后检查 MP4 `ftyp`，再交给 FFmpeg。
5. 解析失败或重新获取 URL 后，不得复用旧密钥。

#### 5.3.1 视频号解密算法

首版使用本地 ISAAC64 密钥流加 XOR 的方式解密，不使用 AES，也不把媒体 URL 或 `decode_key` 发送给在线解密网站。

```text
TikHub 同一次响应中的媒体 URL、URL Token、decode_key
  → 下载完整加密媒体到任务临时目录
  → Python 通过 stdin 将字符串 decode_key 交给本地 Node 桥接
  → Playwright 仅访问 127.0.0.1 页面并加载随项目分发的 WASM
  → 使用 decode_key 初始化兼容的 ISAAC64 实现
  → 生成固定 131072 字节密钥流
  → 将整段密钥流按字节反转
  → 加密文件前 min(131072, file_size) 字节逐字节 XOR
  → 131072 字节之后的数据原样复制
  → 写入独立的解密临时文件
  → 检查 MP4 ftyp
  → 使用 ffprobe 二次验证
```

XOR 规则：

```text
limit = min(131072, encrypted_file_size)
decrypted[i] = encrypted[i] XOR reversed_key_stream[i]  # 0 <= i < limit
decrypted[i] = encrypted[i]                             # i >= 131072
```

实现约束：

1. 将 `decode_key` 作为字符串接收和保存，禁止先经过 JavaScript `Number` 等可能丢失精度的类型。
2. 固定生成完整的 131072 字节密钥流后再整体反转；文件小于 128 KiB 时，只使用反转后密钥流的前 `file_size` 字节。
3. 首版采用“输入加密文件 + 独立输出解密文件”，不原地覆盖，避免异常中断破坏排错现场。
4. 解密后先检查字节偏移 4～7 是否为 ASCII `ftyp`，再运行 `ffprobe`；两项验证均通过后才允许进入 FFmpeg 音频提取。
5. `ftyp` 或 `ffprobe` 验证失败时抛出 `MediaDecryptError`，不得尝试将损坏媒体交给 ASR。
6. 当前算法必须使用一个已知可成功播放的真实视频号样本建立测试向量，锁定 ISAAC64 初始化、字节序和反转行为，避免不同语言实现产生偏差。
7. 若 TikHub 后续返回新的解密方案标识，不得猜测兼容；应明确报错并新增独立 `decrypt_scheme` 实现。
8. 浏览器禁止访问外网；媒体本体不进入浏览器/CDP，Playwright 只返回 131072 字节密钥流。
9. `decode_key` 通过 subprocess stdin 传递，不得出现在命令行参数、stdout 或错误日志中。

#### 5.3.2 后续 Range 解密规则

无视频落盘模式继续使用同一算法，但本地代理只转换请求区间与 `[0, 131072)` 的重叠部分：

```text
requested_range ∩ [0, 131072)  → 按绝对文件偏移使用 reversed_key_stream XOR
requested_range ∩ [131072, ∞)  → 原样透传
```

代理必须支持 FFmpeg 的单段和多段 Range/seek，并保持上游与下游的 `Content-Range`、文件总长度和字节偏移一致。

### 5.4 小红书

首选接口：

```http
GET /api/v1/xiaohongshu/app_v2/get_video_note_detail
    ?share_text=...
```

处理规则：

1. 支持 `xiaohongshu.com` 长链接、`xhslink.com` 和 `xhslink.cn` 短链接。
2. 本 Skill 只处理视频逐字稿，因此直接调用视频笔记接口，不先调用图文接口做类型探测，以减少一次可能的付费请求。
3. 如果返回的是图文笔记或没有视频播放地址，返回“当前仅支持小红书视频笔记”，不继续调用其他付费详情接口。
4. 调用前先做域名和分享链接格式校验；TikHub 官方提示，无效 ID、错误笔记类型或上游服务异常也可能产生计费。
5. 将 App V2 作为首选；只有临时供应商故障才考虑 Web V3 等降级接口。
6. 小红书媒体按普通播放地址下载；真实样本验证前，不假定所有地址都不需要 Referer、User-Agent 或 Cookie。

官方接口参考：

- 抖音：[App V3 分享链接解析](https://docs.tikhub.io/186826220e0)
- 小红书：[App V2 视频笔记详情](https://docs.tikhub.io/420136392e0)
- 小红书：[Web V3 笔记详情](https://docs.tikhub.io/438852168e0)
- TikHub：[API Swagger/OpenAPI](https://api.tikhub.io/)
- TikHub：[定价说明](https://tikhub.io/pricing)

## 6. 模块划分

```text
input_parser
  → platform_detector
  → tikhub_client
  → platform_resolvers
      ├─ douyin
      ├─ wechat_channels
      └─ xiaohongshu
  → media_pipeline
      ├─ downloader
      ├─ wechat_decryptor
      └─ audio_extractor
  → qwen_transcriber
  → transcript_formatter
  → cleanup_manager
```

- `input_parser`：从分享文本中提取 URL，保留原始输入用于排错。
- `platform_detector`：根据最终跳转域名和 URL 结构识别平台。
- `tikhub_client`：统一鉴权、超时、重试、业务错误和请求日志。
- `platform_resolvers`：封装各平台接口与字段映射，不负责下载媒体。
- `downloader`：流式下载、限制文件大小、处理超时和重定向。
- `wechat_decryptor`：只处理视频号加密媒体。
- `audio_extractor`：调用 FFmpeg，输出 ASR 所需音频。
- `qwen_transcriber`：调用 Qwen ASR 并返回原始识别结果。
- `transcript_formatter`：生成纯文本、Markdown 及可选真实时间戳分段。
- `cleanup_manager`：无论成功或失败都清理临时文件和敏感信息。

## 7. 统一媒体模型

各平台响应必须转换成统一结构，下游不得直接依赖 TikHub 原始 JSON 路径：

```text
provider             # tikhub
platform             # douyin / wechat_channels / xiaohongshu
source_url
platform_id          # 始终按字符串保存
content_type         # video
title
author
duration_seconds
download_url
download_headers     # 可选，不写入日志
is_encrypted
decrypt_scheme       # 视频号固定为 isaac64-xor-first-128k；其他平台为空
url_token            # 视频号使用
decrypt_key          # 视频号使用
request_id
raw_response
```

`raw_response` 仅用于受控调试。默认不得长期保存包含媒体地址、Token 或密钥的完整响应。

## 8. 费用控制

- TikHub 是首选且首版唯一默认启用的 Provider。
- 每个输入优先只调用一个详情接口。
- 抖音默认不请求高清播放地址。
- 小红书默认直接请求视频详情，不先付费探测图文类型。
- 不对私密、删除、图文笔记、参数错误等永久失败切换接口。
- 只对网络超时、429、5xx 和明确的临时上游错误有限重试，最多三次。
- 记录平台、接口、`request_id`、是否计费成功和失败分类，不记录密钥。
- 接口价格属于外部配置，文档只记录当前决策，不把价格硬编码进业务逻辑。

## 9. 临时文件与无视频落盘

首版采用任务级临时目录：

```text
task-temp/
  encrypted-video     # 仅视频号可能存在
  decrypted-video     # 仅视频号可能存在
  source-video        # 抖音/小红书可能存在
  audio
```

- 任务成功或异常退出后全部删除。
- 使用 `try/finally` 或等效机制保证清理。
- 当前版本不提供保留失败媒体的调试模式，统一由任务级 `TemporaryDirectory` 清理。
- 后续 `streaming` 模式中，抖音和小红书由 FFmpeg 直接读取远程流；视频号通过支持 HTTP Range 的本地解密代理读取。
- 即使视频不落盘，网络侧仍可能读取完整媒体，ASR 仍需要接收音频数据。

## 10. 安全要求

- API Token 只能放在 Authorization 请求头。
- 日志脱敏 Authorization、`url_token`、`decrypt_key`、Cookie 和临时媒体 URL。
- `decode_key` 只在任务内存和受控临时流程中使用，不写入逐字稿、长期缓存或错误堆栈。
- 下载仅允许 HTTPS，并防止重定向到本机或内网地址。
- 设置最大重定向次数、媒体大小、视频时长、连接超时和读取超时。
- 不依据扩展名判断媒体有效性；使用内容类型、文件头和 FFmpeg 探测共同校验。
- 平台作品 ID 始终使用字符串，避免大整数精度丢失。

## 11. 错误分类

```text
InvalidInput              # 空输入、链接格式错误、平台不支持
UnsupportedContent        # 小红书图文笔记、非视频内容
ContentUnavailable        # 私密、删除、地区限制
ProviderAuthError         # TikHub Token 无效
ProviderBalanceError      # TikHub 余额不足
ProviderTransientError    # 429、5xx、临时上游错误
MediaDownloadError        # 下载、重定向、超时或大小限制
MediaDecryptError         # 视频号密钥或媒体不匹配
AudioExtractError         # FFmpeg 失败
TranscriptionError        # Qwen ASR 失败
CleanupError              # 临时文件清理失败
```

只有 `ProviderTransientError` 可以触发同一接口有限重试或未来的备用 Provider。永久内容错误不得重复调用付费接口。

## 12. 验收标准

首版必须满足：

1. 各使用一个有效抖音、视频号、小红书视频笔记样本，均能输出逐字稿。
2. 含前后文的完整分享文案和纯链接均能识别平台。
3. 小红书图文笔记返回明确的不支持提示，不进入下载或 ASR。
4. 视频号只有在 URL、Token、密钥属于同一响应，并按 ISAAC64 + 前 128 KiB XOR 解密且通过 `ftyp`、`ffprobe` 验证后才进入 FFmpeg。
5. 三个平台共用同一音频提取、ASR、格式化和清理流程。
6. 下载、解密、FFmpeg、ASR 任一阶段失败时，错误能定位到具体阶段。
7. 正常完成和异常退出后，临时目录不残留视频、音频、Token 或密钥。
8. 日志中不出现完整 TikHub Token、媒体 Token、Cookie 或解密密钥。
9. 空输入、无效链接、私密/删除内容、超大文件、下载中断和 ASR 失败均有测试覆盖。
10. 视频号解密测试至少覆盖：正常文件、小于 128 KiB 文件、错误密钥、URL 与密钥不匹配、截断文件和已知测试向量。
11. Markdown 输出包含采集时间、原始链接、平台、作品 ID、作者、标题/描述、时长和清洗逐字稿，不包含分句逐字稿。
12. `--output` 指向目录时，Markdown 文件名符合 `文案前8个有效文字_YYYYMMDD_HHMMSS.md`，空格、换行和标点不计入前 8 个文字。
13. 用户克隆仓库并从根目录启动 Codex 或 Claude Code 时，对应 Agent 能发现同名项目 Skill，并读取同一份核心工作流。
14. 初始化脚本不得覆盖已有 `.env`；`--check` 只检查本地依赖和配置，不显示密钥、不访问 TikHub 或 Qwen。

后续流式模式还应满足：

1. 抖音和小红书至少各验证一种 FFmpeg 远程流读取方式。
2. 视频号本地解密代理支持单段和多段 HTTP Range。
3. `moov` 位于文件尾部的视频仍可提取音频。
4. 任务过程中不生成完整加密或解密视频文件。
5. 流式与临时文件模式输出的音频时长和逐字稿结果基本一致。

## 13. 实施顺序

1. 从 `E:\6-视频号项目` 提取现有分享文本解析、媒体下载、视频号解密、FFmpeg 和 Qwen ASR 的最小代码闭环。
2. 建立统一 `MediaDescriptor`、错误类型和 TikHub 客户端。
3. 实现抖音 Resolver，并用一个真实样本验证下载与 ASR。
4. 实现视频号 Resolver 和本地 ISAAC64 解密链路；先用已知样本建立测试向量，再验证 URL、Token、密钥配对及 `ftyp`、`ffprobe` 校验。
5. 实现小红书 Resolver，分别验证视频笔记和图文笔记的行为。
6. 统一临时文件清理、敏感日志和三平台回归测试。
7. 完成稳定版后再评估无视频落盘的流式模式。

## 14. 当前实施状态

已完成：

- 三平台分享文案/链接识别、统一 `MediaDescriptor` 和领域错误分类。
- TikHub 三平台解析及模拟响应测试；永久错误不降级调用额外付费接口。
- HTTPS 公网地址校验、流式大小限制、临时文件和原子下载。
- FFmpeg 16 kHz 单声道音频提取及 ffprobe 校验。
- Qwen `qwen3-asr-flash` 内联请求、180 秒分块、真实时间戳归一化和三种格式输出。
- 视频号 Node + Playwright + WASM 密钥流、前 128 KiB XOR、`ftyp`/ffprobe 双重验证。
- 使用本地真实视频号加密样本完成 14,088,528 字节解密验证；样本和密钥未提交。
- CLI 编排和成功/失败临时目录清理；单元回归不调用付费 API。
- 本地 Markdown 归档格式只包含稳定媒体元数据和清洗逐字稿；显式 timestamps/SRT 输出仍只使用真实时间戳。
- 输出目录模式自动使用逐字稿前 8 个有效文字和采集时间命名；显式文件路径及 stdout 行为保持兼容。
- 已提供 Codex、Claude Code 仓库级 Skill 发现入口，两端引用同一份核心 Skill。
- 已提供跨平台初始化与无网络配置检查脚本，并覆盖 `.env` 防覆盖、API 配置和本地安装流程测试。
- 已提供根 README，覆盖克隆、初始化、API 配置、两种 Agent、CLI、故障排查和安全边界。

待外部验收：

- 使用当前有效的抖音、视频号和小红书视频分享链接分别完成 TikHub 在线解析和端到端 ASR。
- 在线验收会产生 TikHub/Qwen 调用费用，必须由使用者提供有效环境变量并主动执行。
- 无完整视频落盘的 Range/streaming 模式仍属于后续阶段，不在当前实现中。
