"""Qwen ASR 与逐字稿格式化测试。"""

from __future__ import annotations

from contextlib import nullcontext
from pathlib import Path
from typing import Any

import pytest
from spoken_transcript.errors import TranscriptionError
from spoken_transcript.models import TranscriptionResult, TranscriptSegment
from spoken_transcript.transcription.formatter import format_transcript
from spoken_transcript.transcription.qwen import QwenConfig, transcribe_audio


class FakePoster:
    """依次返回预设 Qwen 响应并记录请求。"""

    def __init__(self, responses: list[dict[str, Any]]) -> None:
        self.responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    def post_json(
        self,
        url: str,
        *,
        headers: dict[str, str],
        payload: dict[str, Any],
        timeout: float,
    ) -> dict[str, Any]:
        self.calls.append(
            {"url": url, "headers": headers, "payload": payload, "timeout": timeout}
        )
        return self.responses.pop(0)


def qwen_config(**overrides: Any) -> QwenConfig:
    """创建不依赖真实密钥的测试配置。"""

    values = {
        "api_key": "test-key",
        "workspace_id": "workspace-test",
        "max_inline_bytes": 100,
    }
    values.update(overrides)
    return QwenConfig(**values)


def test_transcribe_audio_uses_inline_data_without_fabricating_segments(tmp_path: Path) -> None:
    """纯文本响应应保持 segments 为空，不能按字数伪造时间。"""

    audio_path = tmp_path / "speech.wav"
    audio_path.write_bytes(b"RIFFaudio")
    poster = FakePoster(
        [
            {
                "model": "qwen3-asr-flash",
                "choices": [
                    {
                        "message": {
                            "content": "这是逐字稿。",
                            "annotations": [{"type": "audio_info", "language": "zh"}],
                        }
                    }
                ],
                "usage": {"total_tokens": 12},
            }
        ]
    )

    result = transcribe_audio(audio_path, config=qwen_config(), poster=poster)

    assert result.text == "这是逐字稿。"
    assert result.segments == ()
    assert result.language == "zh"
    call = poster.calls[0]
    assert call["url"].endswith("/compatible-mode/v1/chat/completions")
    assert call["headers"]["Authorization"] == "Bearer test-key"
    audio_data = call["payload"]["messages"][0]["content"][0]["input_audio"]["data"]
    assert audio_data.startswith("data:audio/wav;base64,")


def test_transcribe_audio_keeps_only_real_valid_timestamps(tmp_path: Path) -> None:
    """响应中的毫秒时间戳应转换为严格合法的模型分段。"""

    audio_path = tmp_path / "speech.wav"
    audio_path.write_bytes(b"audio")
    poster = FakePoster(
        [
            {
                "output": {
                    "text": "第一句。",
                    "sentences": [
                        {"begin_time": 1200, "end_time": 2500, "text": "第一句。"},
                        {"begin_time": 3000, "end_time": 3000, "text": "无效时间"},
                    ],
                }
            }
        ]
    )

    result = transcribe_audio(audio_path, config=qwen_config(), poster=poster)

    assert result.segments == (TranscriptSegment(1, 1.2, 2.5, "第一句。"),)


def test_transcribe_audio_splits_oversized_audio_and_merges_text(tmp_path: Path) -> None:
    """超出内联限制时应分块请求，并且无时间戳响应仍保持为空。"""

    audio_path = tmp_path / "speech.wav"
    audio_path.write_bytes(b"0123456789")
    first_chunk = tmp_path / "chunk-1.wav"
    second_chunk = tmp_path / "chunk-2.wav"
    first_chunk.write_bytes(b"one")
    second_chunk.write_bytes(b"two")
    poster = FakePoster(
        [
            {"choices": [{"message": {"content": "第一段"}}]},
            {"choices": [{"message": {"content": "第二段"}}]},
        ]
    )

    result = transcribe_audio(
        audio_path,
        config=qwen_config(max_inline_bytes=5),
        poster=poster,
        chunker=lambda _path, _seconds: nullcontext([first_chunk, second_chunk]),
    )

    assert result.text == "第一段\n第二段"
    assert result.segments == ()
    assert len(poster.calls) == 2
    assert result.raw_response["chunked"] is True


def test_transcribe_audio_rejects_empty_text(tmp_path: Path) -> None:
    """没有可用文本的响应必须明确失败。"""

    audio_path = tmp_path / "speech.wav"
    audio_path.write_bytes(b"audio")
    poster = FakePoster([{"choices": [{"message": {"content": ""}}]}])

    with pytest.raises(TranscriptionError, match="未返回可用文本"):
        transcribe_audio(audio_path, config=qwen_config(), poster=poster)


def test_format_transcript_supports_text_timestamps_and_srt() -> None:
    """真实分段可输出时间戳文本和 SRT。"""

    result = TranscriptionResult(
        provider="dashscope_qwen_asr",
        model="qwen3-asr-flash",
        language="zh",
        text="第一句。",
        segments=(TranscriptSegment(1, 1.2, 2.5, "第一句。"),),
    )

    assert format_transcript(result, "text") == "第一句。"
    assert format_transcript(result, "timestamps") == (
        "[00:00:01.200 --> 00:00:02.500] 第一句。"
    )
    assert format_transcript(result, "srt") == (
        "1\n00:00:01,200 --> 00:00:02,500\n第一句。\n"
    )


def test_format_transcript_rejects_timestamp_output_without_segments() -> None:
    """缺少真实时间戳时不得降级生成伪造的 SRT。"""

    result = TranscriptionResult(
        provider="dashscope_qwen_asr",
        model="qwen3-asr-flash",
        language="zh",
        text="只有文本",
    )

    with pytest.raises(ValueError, match="真实时间戳"):
        format_transcript(result, "srt")
