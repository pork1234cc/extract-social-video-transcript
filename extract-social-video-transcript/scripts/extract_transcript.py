"""三平台口播逐字稿提取命令行入口。"""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable, Sequence
from datetime import datetime
from pathlib import Path

from spoken_transcript.errors import TranscriptError
from spoken_transcript.feishu import FeishuBitableClient, FeishuBitableConfig
from spoken_transcript.workflow import TranscriptJobResult, run_transcript_job

WorkflowRunner = Callable[..., TranscriptJobResult]
FeishuWriter = Callable[..., str]


def _configure_console_encoding() -> None:
    """在 Windows 命令行中优先使用 UTF-8 输出。"""

    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass


def _load_local_environment() -> None:
    """从当前目录或 Skill 根目录读取首个 `.env`，且不覆盖进程变量。"""

    candidates = [
        Path.cwd() / ".env",
        Path(__file__).resolve().parents[1] / ".env",
    ]
    visited: set[Path] = set()
    for candidate in candidates:
        resolved = candidate.resolve()
        if resolved in visited:
            continue
        visited.add(resolved)
        if not resolved.is_file():
            continue
        for line in resolved.read_text(encoding="utf-8-sig").splitlines():
            normalized = line.strip()
            if normalized.startswith("export "):
                normalized = normalized[7:].strip()
            if not normalized or normalized.startswith("#") or "=" not in normalized:
                continue
            key, value = normalized.split("=", 1)
            key = key.strip()
            if key and key not in os.environ:
                os.environ[key] = value.strip().strip('"').strip("'")
        return


def build_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器。"""

    parser = argparse.ArgumentParser(description="提取抖音、视频号或小红书视频逐字稿")
    parser.add_argument("--input", help="分享文案或视频链接；省略时从 stdin 读取")
    parser.add_argument("--output", type=Path, help="UTF-8 逐字稿输出路径")
    parser.add_argument(
        "--format",
        choices=("text", "markdown", "timestamps", "srt"),
        default=os.environ.get("TRANSCRIPT_OUTPUT_FORMAT", "text").strip().lower() or "text",
        help="输出格式，支持本地 Markdown，默认读取 TRANSCRIPT_OUTPUT_FORMAT 或使用 text",
    )
    feishu_group = parser.add_mutually_exclusive_group()
    feishu_group.add_argument(
        "--feishu",
        dest="feishu",
        action="store_true",
        default=True,
        help="将提取结果按字段写入飞书多维表格（默认开启）",
    )
    feishu_group.add_argument(
        "--no-feishu",
        dest="feishu",
        action="store_false",
        help="本次提取不写入飞书多维表格",
    )
    return parser


def _input_text(args: argparse.Namespace, parser: argparse.ArgumentParser) -> str:
    """优先使用参数，否则从非交互 stdin 读取。"""

    if args.input is not None:
        return str(args.input)
    if not sys.stdin.isatty():
        return sys.stdin.read()
    parser.error("必须提供 --input，或通过 stdin 传入分享文案")
    raise AssertionError("argparse.error 应终止执行")


def _write_output(path: Path, text: str) -> None:
    """以 UTF-8 临时文件原子替换目标逐字稿。"""

    path.parent.mkdir(parents=True, exist_ok=True)
    partial_path = path.with_name(f"{path.name}.part")
    try:
        partial_path.write_text(text, encoding="utf-8")
        partial_path.replace(path)
    except OSError:
        try:
            partial_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def _resolve_output_path(
    requested_path: Path,
    result: TranscriptJobResult,
    *,
    output_format: str,
    collected_at: datetime,
) -> Path:
    """将输出目录转换为“前 8 个有效文字_采集时间”文件路径。"""

    if requested_path.exists() and not requested_path.is_dir():
        return requested_path
    if not requested_path.exists() and requested_path.suffix:
        return requested_path

    prefix = "".join(
        character
        for character in result.transcription.text
        if character.isalnum()
    )[:8]
    if not prefix:
        prefix = "逐字稿"
    suffix_by_format = {
        "markdown": ".md",
        "srt": ".srt",
        "text": ".txt",
        "timestamps": ".txt",
    }
    timestamp = collected_at.strftime("%Y%m%d_%H%M%S")
    return requested_path / f"{prefix}_{timestamp}{suffix_by_format[output_format]}"


def _print_metadata(result: TranscriptJobResult) -> None:
    """只向 stderr 输出不含 URL、Token 或密钥的任务摘要。"""

    fields = [
        f"平台: {result.media.platform.value}",
        f"作品 ID: {result.media.platform_id}",
    ]
    if result.media.title:
        fields.append(f"标题: {result.media.title}")
    if result.media.author:
        fields.append(f"作者: {result.media.author}")
    print(" | ".join(fields), file=sys.stderr)


def _write_feishu_record(
    result: TranscriptJobResult,
    *,
    collected_at: datetime,
) -> str:
    """从环境加载飞书配置并写入一条多维表格记录。"""

    client = FeishuBitableClient(FeishuBitableConfig.from_env())
    return client.write_transcript(result, collected_at=collected_at)


def main(
    argv: Sequence[str] | None = None,
    *,
    workflow_runner: WorkflowRunner = run_transcript_job,
    feishu_writer: FeishuWriter = _write_feishu_record,
) -> int:
    """运行三平台逐字稿提取命令。"""

    _configure_console_encoding()
    _load_local_environment()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        collected_at = datetime.now().astimezone()
        result = workflow_runner(
            _input_text(args, parser),
            output_format=args.format,
        )
        _print_metadata(result)
        if args.output is None:
            print(result.rendered_text)
        else:
            output_path = _resolve_output_path(
                args.output,
                result,
                output_format=args.format,
                collected_at=collected_at,
            )
            _write_output(output_path, result.rendered_text)
            print(f"逐字稿已保存: {output_path}", file=sys.stderr)
        if args.feishu:
            feishu_writer(result, collected_at=collected_at)
            print("飞书多维表格写入成功", file=sys.stderr)
    except (TranscriptError, ValueError, OSError) as error:
        print(f"错误: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("错误: 用户已取消任务", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
