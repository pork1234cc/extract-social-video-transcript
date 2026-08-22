# 三平台口播逐字稿提取 Skill

从抖音、视频号和小红书视频笔记的分享文案或链接中提取口播逐字稿。项目使用 TikHub 解析媒体、FFmpeg 提取音频、Qwen ASR 识别语音，并在本地完成视频号媒体解密。

同一仓库可直接用于 Codex 或 Claude Code。用户只需选择自己使用的 Agent，不需要同时安装两套环境；也可以完全绕过 Agent，通过 CLI 运行。

## 支持范围

| 平台 | 状态 | 说明 |
| --- | --- | --- |
| 抖音 | 支持 | 接收分享文案、长链接或短链接 |
| 视频号 | 支持 | 本地 Node.js、Playwright 和 WASM 解密，不向第三方解密站点发送密钥 |
| 小红书 | 支持视频笔记 | 不支持图文笔记 OCR |

输出支持 Markdown、纯文本、真实时间戳和 SRT。既可以处理单条分享文案，也可以读取每行一个链接的 `.md` 或 `.txt` 文件并依次批量提取。默认本地归档使用 Markdown，只包含基础信息和清洗逐字稿；提取成功后会自动写入飞书多维表格，缺少的目标字段会自动创建。

## 使用前准备

请先安装并加入 `PATH`：

- Git
- Python 3.12
- Node.js 20 或更高版本
- FFmpeg 和 ffprobe
- Codex 或 Claude Code，二选一即可；仅使用 CLI 时都不需要

还需要准备：

- TikHub API Key
- 阿里云百炼 DashScope API Key
- Qwen ASR Workspace ID，或者完整的 Qwen ASR 兼容接口地址

TikHub 和 Qwen 均可能产生调用费用。初始化、环境检查和自动测试不会调用这两个业务 API。

## 克隆与初始化

### Windows PowerShell

```powershell
git clone https://github.com/pork1234cc/extract-social-video-transcript.git
Set-Location .\extract-social-video-transcript
py -3.12 .\scripts\bootstrap.py
```

### macOS 或 Linux

```bash
git clone https://github.com/pork1234cc/extract-social-video-transcript.git
cd extract-social-video-transcript
python3.12 scripts/bootstrap.py
```

初始化脚本会：

1. 检查 Python、Node.js、FFmpeg 和 ffprobe。
2. 创建项目根目录 `.venv`。
3. 在视频号工具目录执行锁定版本的 `npm ci`。
4. 安装 Playwright Chromium。
5. 从 `.env.example` 创建 `.env`；如果 `.env` 已存在则绝不覆盖。

初始化会下载 Node.js 依赖和 Chromium，需要网络连接。脚本不会自动安装系统级的 Python、Node.js 或 FFmpeg，缺少时会明确提示。

## 配置 API

打开项目根目录的 `.env`，至少填写：

```env
TIKHUB_API_KEY=你的_TikHub_Key
DASHSCOPE_API_KEY=你的_DashScope_Key
DASHSCOPE_ASR_WORKSPACE_ID=你的_Workspace_ID
```

如果已经有完整的 Qwen ASR OpenAI 兼容接口地址，可以不填 Workspace ID，改为：

```env
DASHSCOPE_ASR_BASE_URL=https://你的兼容接口地址/v1
```

配置完成后执行无网络检查：

```powershell
py -3.12 .\scripts\bootstrap.py --check
```

检查过程只验证本地依赖和配置项是否存在，不会显示密钥，也不会请求 TikHub 或 Qwen。

## 使用 Codex

从仓库根目录启动 Codex。Codex 会从 `.agents/skills/` 自动发现项目 Skill：

```powershell
codex
```

可以直接描述任务：

```text
提取这个视频的口播逐字稿：https://v.douyin.com/...
```

也可以显式调用：

```text
$extract-social-video-transcript 提取这个分享链接并保存为 Markdown：https://...
```

## 使用 Claude Code

从仓库根目录启动 Claude Code。Claude Code 会从 `.claude/skills/` 自动发现项目 Skill：

```powershell
claude
```

可以直接描述任务，或显式调用：

```text
/extract-social-video-transcript 提取这个分享链接并保存为 Markdown：https://...
```

如果 Skill 是在 Agent 已启动后首次加入仓库，重新启动一次 Agent 即可刷新发现结果。

## 直接使用 CLI

### Windows PowerShell

```powershell
.\.venv\Scripts\python.exe .\extract-social-video-transcript\scripts\extract_transcript.py `
  --input "分享文案或链接" `
  --format markdown `
  --output .\output
```

### macOS 或 Linux

```bash
./.venv/bin/python extract-social-video-transcript/scripts/extract_transcript.py \
  --input "分享文案或链接" \
  --format markdown \
  --output ./output
```

`--output` 指向目录时，文件名采用 `逐字稿前8个有效文字_YYYYMMDD_HHMMSS.md`。省略 `--output` 时，逐字稿写到标准输出。

批量提取时，先准备 UTF-8 编码的 `.md` 或 `.txt` 文件，每个非空行放一个链接，然后执行：

```powershell
.\.venv\Scripts\python.exe .\extract-social-video-transcript\scripts\extract_transcript.py `
  --batch-file .\links.md `
  --format markdown `
  --output .\output
```

```bash
./.venv/bin/python extract-social-video-transcript/scripts/extract_transcript.py \
  --batch-file ./links.txt \
  --format markdown \
  --output ./output
```

批量模式严格按首次出现顺序串行执行。空行会被忽略；使用现有链接提取规则规范化后，完全相同的 URL 只处理一次，不会把不同短链或查询参数不同的 URL 合并。单条失败会记录所在行并继续处理，其余成功结果仍会保存并按默认配置写入飞书。结束时输出总行数、有效链接数、重复跳过数、成功数和失败数；只要有一条失败，退出码就是 `1`。批量模式省略 `--output` 时默认保存到当前目录的 `output`，显式传入时必须是目录；文件名冲突时会自动追加数字序号。

可用格式：

- `markdown`：推荐的本地归档格式。
- `text`：仅输出清洗后的纯文本。
- `timestamps`：仅在 Qwen 返回真实时间戳时可用。
- `srt`：仅在 Qwen 返回真实时间戳时可用。

## 写入飞书多维表格

飞书写入默认开启。先在飞书开放平台创建企业自建应用，为它开通“查看、评论、编辑和管理多维表格”权限并发布版本；同时启用机器人能力，将应用添加为目标多维表格的文档应用并授予编辑权限。

在 `.env` 中填写：

```env
FEISHU_APP_ID=你的飞书应用_ID
FEISHU_APP_SECRET=你的飞书应用密钥
FEISHU_BITABLE_APP_TOKEN=目标多维表格_App_Token
FEISHU_BITABLE_TABLE_ID=目标数据表_Table_ID
```

运行：

```powershell
.\.venv\Scripts\python.exe .\extract-social-video-transcript\scripts\extract_transcript.py `
  --input "分享文案或链接" `
  --format markdown `
  --output .\output
```

脚本会写入 `口播文案`、`平台`、`作品ID`、`标题`、`作者`、`原链接`、`时长（秒）` 和 `采集时间`。缺少字段时自动创建；同名字段类型不兼容时停止写入，不会修改已有字段。本地文件会先于飞书写入保存，所以配置缺失或飞书失败不会删除已经生成的逐字稿，但命令会返回错误。单次只需本地提取时添加 `--no-feishu`；旧命令中的 `--feishu` 仍然兼容。

## 开发与验证

需要运行测试时，在初始化命令后添加 `--dev`：

```powershell
py -3.12 .\scripts\bootstrap.py --dev
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest --basetemp .\pytest-tmp-local
```

默认测试使用模拟响应，不产生 TikHub、Qwen 或飞书在线调用。在线集成测试必须由使用者明确配置并主动执行。

## 常见问题

### 提示未找到 FFmpeg 或 ffprobe

安装 FFmpeg，并确保初始化时 `PATH` 中能找到 `ffmpeg` 和 `ffprobe`。初始化完成后，如果运行任务时希望固定使用特定可执行文件，可以在 `.env` 中分别填写 `FFMPEG_PATH` 和 `FFPROBE_PATH` 的绝对路径。

### 视频号提示缺少 Node 依赖或 Chromium

重新执行初始化脚本。不要手工提交 `node_modules/`；依赖会根据 `package-lock.json` 重建。

### Qwen 提示缺少 Workspace ID 或基础地址

必须配置 `DASHSCOPE_ASR_WORKSPACE_ID` 或 `DASHSCOPE_ASR_BASE_URL` 其中之一。基础地址必须使用 HTTPS。

### Agent 没有发现 Skill

确认从 Git 仓库根目录或其子目录启动 Agent，然后重新启动会话。Codex 入口位于 `.agents/skills/`，Claude Code 入口位于 `.claude/skills/`。

## 安全说明

- 不要把真实密钥写入 `.env.example`、README、Issue 或日志。
- 不记录飞书 App Secret、`tenant_access_token` 或目标表访问凭证。
- `.env`、临时媒体、输出目录、浏览器依赖和本地虚拟环境均已排除在 Git 提交之外。
- 视频号 `decode_key` 仅通过本地进程 stdin 传递，不写入命令行参数或逐字稿。
- 下载只允许 HTTPS 公网地址，并限制媒体大小和重定向目标。
- 成功或失败后都会清理任务临时媒体。

更详细的环境变量和限制见 [`extract-social-video-transcript/references/configuration.md`](extract-social-video-transcript/references/configuration.md)。

## 免责声明

本项目按“现状”提供，不作任何明示或默示保证。使用本项目所产生的风险由使用者自行承担，作者或版权持有人不对因使用本项目而产生的任何索赔、损失或其他责任负责。

使用者应自行承担 TikHub、阿里云百炼及其他第三方服务产生的费用，并负责遵守相关平台服务条款、内容版权、个人隐私及所在地适用法律法规。请仅处理自己拥有合法访问权和使用权的内容。

本项目是独立的开源项目，与抖音、微信、小红书、TikHub、阿里云及其关联主体不存在隶属、授权、认可或背书关系。项目中涉及的产品名称和商标归其各自权利人所有。
