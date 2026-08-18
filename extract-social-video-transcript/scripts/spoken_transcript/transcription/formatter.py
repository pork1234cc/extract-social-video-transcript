"""纯文本和时间戳逐字稿格式化模块。"""

from __future__ import annotations

from ..models import TranscriptionResult


def format_transcript(result: TranscriptionResult, output_format: str = "text") -> str:
    """将统一逐字稿结果输出为 text、timestamps 或 srt。"""

    normalized = output_format.strip().lower()
    if normalized == "text":
        return result.text.strip()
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


def _format_time(seconds: float, *, srt: bool) -> str:
    """格式化毫秒精度时间，SRT 使用逗号分隔毫秒。"""

    total_ms = max(0, round(seconds * 1000))
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, milliseconds = divmod(remainder, 1000)
    separator = "," if srt else "."
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}{separator}{milliseconds:03d}"
