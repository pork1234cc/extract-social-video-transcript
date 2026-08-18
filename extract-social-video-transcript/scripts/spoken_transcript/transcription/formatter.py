"""纯文本、Markdown 和时间戳逐字稿格式化模块。"""

from __future__ import annotations

from datetime import datetime

from ..models import MediaDescriptor, TranscriptionResult


def format_transcript(
    result: TranscriptionResult,
    output_format: str = "text",
    *,
    media: MediaDescriptor | None = None,
    collected_at: datetime | None = None,
) -> str:
    """将统一逐字稿结果输出为 text、Markdown、timestamps 或 srt。"""

    normalized = output_format.strip().lower()
    if normalized == "text":
        return result.text.strip()
    if normalized in {"markdown", "md"}:
        if media is None:
            raise ValueError("生成 Markdown 逐字稿必须提供媒体元数据")
        return _format_markdown(result, media, collected_at=collected_at)
    if normalized not in {"timestamps", "srt"}:
        raise ValueError(f"不支持的逐字稿格式: {output_format}")
    if not result.segments:
        raise ValueError("ASR 响应没有真实时间戳，无法生成时间戳逐字稿")
    if normalized == "timestamps":
        return "\n".join(
            (
                f"[{_format_time(segment.start_seconds, srt=False)} --> "
                f"{_format_time(segment.end_seconds, srt=False)}] {segment.text}"
            )
            for segment in result.segments
        )
    blocks = [
        "\n".join(
            [
                str(index),
                (
                    f"{_format_time(segment.start_seconds, srt=True)} --> "
                    f"{_format_time(segment.end_seconds, srt=True)}"
                ),
                segment.text,
            ]
        )
        for index, segment in enumerate(result.segments, 1)
    ]
    return "\n\n".join(blocks) + "\n"


def _format_markdown(
    result: TranscriptionResult,
    media: MediaDescriptor,
    *,
    collected_at: datetime | None,
) -> str:
    """生成包含稳定媒体元数据和无时间戳分句的 Markdown。"""

    title = _single_line(media.title) or f"{media.platform.value} 逐字稿"
    captured_at = collected_at or datetime.now().astimezone()
    duration = media.duration_seconds
    if duration is None:
        duration = result.duration_seconds
    rows = [
        ("采集时间", captured_at.strftime("%Y-%m-%d %H:%M:%S")),
        ("原始链接", media.source_url),
        ("平台", media.platform.value),
        ("作品 ID", media.platform_id),
        ("作者", media.author or "未提供"),
        ("标题/描述", media.title or "未提供"),
        ("时长", _format_duration(duration)),
    ]
    table = ["| 字段 | 内容 |", "|---|---|"]
    table.extend(f"| {_escape_table(key)} | {_escape_table(value)} |" for key, value in rows)
    sections = [
        f"# {title}",
        "## 基础信息\n\n" + "\n".join(table),
        "## 清洗逐字稿\n\n" + result.text.strip(),
    ]
    lines = [f"- {text}" for text in _markdown_sentence_texts(result)]
    if lines:
        sections.append("## 分句逐字稿\n\n" + "\n".join(lines))
    return "\n\n".join(sections) + "\n"


def _markdown_sentence_texts(result: TranscriptionResult) -> list[str]:
    """优先使用真实 ASR 分段，否则仅按文本边界切句。"""

    if result.segments:
        segment_texts = [
            normalized
            for segment in result.segments
            if (normalized := _single_line(segment.text))
        ]
        if segment_texts:
            return segment_texts
    return _split_sentences(result.text)


def _split_sentences(text: str, *, max_chars: int = 48) -> list[str]:
    """按中文标点或最大字符数切句，不推算任何时间信息。"""

    normalized = _single_line(text)
    if not normalized:
        return []

    sentence_endings = frozenset("。！？!?；;，,")
    sentences: list[str] = []
    buffer: list[str] = []
    for character in normalized:
        buffer.append(character)
        if character in sentence_endings or len(buffer) >= max_chars:
            sentences.append("".join(buffer).strip())
            buffer.clear()
    if buffer:
        sentences.append("".join(buffer).strip())
    return [sentence for sentence in sentences if sentence]


def _escape_table(value: object) -> str:
    """将任意元数据转换成安全的单行 Markdown 表格内容。"""

    text = _single_line(str(value)).replace("\\", "\\\\")
    return text.replace("|", "\\|")


def _single_line(value: str) -> str:
    """折叠空白，避免标题或表格内容破坏 Markdown 结构。"""

    return " ".join(value.split())


def _format_duration(seconds: float | None) -> str:
    """将时长格式化为 MM:SS，超过一小时则使用 HH:MM:SS。"""

    if seconds is None:
        return "未提供"
    total_seconds = max(0, int(seconds + 0.5))
    hours, remainder = divmod(total_seconds, 3600)
    minutes, whole_seconds = divmod(remainder, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}"
    return f"{minutes:02d}:{whole_seconds:02d}"


def _format_time(seconds: float, *, srt: bool) -> str:
    """格式化毫秒精度时间，SRT 使用逗号分隔毫秒。"""

    total_ms = max(0, round(seconds * 1000))
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, milliseconds = divmod(remainder, 1000)
    separator = "," if srt else "."
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}{separator}{milliseconds:03d}"
