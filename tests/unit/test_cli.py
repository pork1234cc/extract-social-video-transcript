"""逐字稿命令行入口测试。"""

from __future__ import annotations

import re
from pathlib import Path

from extract_transcript import main
from spoken_transcript.errors import InvalidInputError
from spoken_transcript.models import MediaDescriptor, Platform, TranscriptionResult
from spoken_transcript.workflow import TranscriptJobResult


def job_result(text: str = "CLI 逐字稿") -> TranscriptJobResult:
    """构造不含敏感字段的命令行测试结果。"""

    media = MediaDescriptor(
        provider="fake",
        platform=Platform.DOUYIN,
        source_url="https://v.douyin.com/test/",
        platform_id="test-id",
        download_url="https://cdn.example/video.mp4",
        title="测试标题",
        author="测试作者",
    )
    transcription = TranscriptionResult(
        provider="fake-asr",
        model="test-model",
        language="zh",
        text=text,
    )
    return TranscriptJobResult(media, transcription, text)


def test_main_writes_utf8_output_and_passes_format(tmp_path: Path, capsys: object) -> None:
    """指定输出时应写入 UTF-8 文件并把格式传给工作流。"""

    output_path = tmp_path / "逐字稿.txt"
    calls: list[tuple[str, str]] = []

    def fake_runner(input_text: str, *, output_format: str) -> TranscriptJobResult:
        calls.append((input_text, output_format))
        return job_result("中文逐字稿")

    exit_code = main(
        [
            "--input",
            "分享 https://v.douyin.com/test/",
            "--format",
            "text",
            "--output",
            str(output_path),
        ],
        workflow_runner=fake_runner,
    )

    assert exit_code == 0
    assert calls == [("分享 https://v.douyin.com/test/", "text")]
    assert output_path.read_text(encoding="utf-8") == "中文逐字稿"
    assert not output_path.with_name("逐字稿.txt.part").exists()
    assert "test-id" in capsys.readouterr().err  # type: ignore[attr-defined]


def test_main_prints_transcript_when_output_is_omitted(capsys: object) -> None:
    """未指定文件时将逐字稿写到 stdout。"""

    exit_code = main(
        ["--input", "https://v.douyin.com/test/"],
        workflow_runner=lambda _text, **_kwargs: job_result(),
    )

    captured = capsys.readouterr()  # type: ignore[attr-defined]
    assert exit_code == 0
    assert captured.out == "CLI 逐字稿\n"
    assert "douyin" in captured.err


def test_main_accepts_markdown_output(tmp_path: Path) -> None:
    """CLI 应接受 markdown 格式并将 UTF-8 内容写入 .md 文件。"""

    output_path = tmp_path / "逐字稿.md"
    calls: list[str] = []

    def fake_runner(_input_text: str, *, output_format: str) -> TranscriptJobResult:
        calls.append(output_format)
        return job_result("# 测试标题\n\n## 清洗逐字稿\n\n中文逐字稿\n")

    exit_code = main(
        [
            "--input",
            "https://v.douyin.com/test/",
            "--format",
            "markdown",
            "--output",
            str(output_path),
        ],
        workflow_runner=fake_runner,
    )

    assert exit_code == 0
    assert calls == ["markdown"]
    assert output_path.read_text(encoding="utf-8").startswith("# 测试标题")


def test_main_generates_clear_markdown_filename_for_output_directory(
    tmp_path: Path,
    capsys: object,
) -> None:
    """输出目录应使用逐字稿前 8 个有效文字和采集时间生成 Markdown 文件名。"""

    output_dir = tmp_path / "output"

    def fake_runner(_input_text: str, *, output_format: str) -> TranscriptJobResult:
        result = job_result(" 很多人吃苹果，都错了！")
        return TranscriptJobResult(
            result.media,
            result.transcription,
            "# 测试标题\n\n## 清洗逐字稿\n\n很多人吃苹果，都错了！\n",
        )

    exit_code = main(
        [
            "--input",
            "https://v.douyin.com/test/",
            "--format",
            "markdown",
            "--output",
            str(output_dir),
        ],
        workflow_runner=fake_runner,
    )

    files = list(output_dir.glob("*.md"))
    assert exit_code == 0
    assert len(files) == 1
    assert re.fullmatch(r"很多人吃苹果都错_\d{8}_\d{6}\.md", files[0].name)
    assert files[0].read_text(encoding="utf-8").startswith("# 测试标题")
    assert str(files[0]) in capsys.readouterr().err  # type: ignore[attr-defined]


def test_main_reads_input_from_stdin(monkeypatch: object) -> None:
    """省略 --input 时允许 Skill 通过 stdin 传递完整分享文案。"""

    class FakeStdin:
        def isatty(self) -> bool:
            return False

        def read(self) -> str:
            return "stdin https://v.douyin.com/test/"

    monkeypatch.setattr("sys.stdin", FakeStdin())  # type: ignore[attr-defined]
    received: list[str] = []

    def fake_runner(input_text: str, **_kwargs: object) -> TranscriptJobResult:
        received.append(input_text)
        return job_result()

    assert main([], workflow_runner=fake_runner) == 0
    assert received == ["stdin https://v.douyin.com/test/"]


def test_main_returns_one_for_domain_error(capsys: object) -> None:
    """领域错误应简洁输出，不暴露 traceback。"""

    def failing_runner(_input: str, **_kwargs: object) -> TranscriptJobResult:
        raise InvalidInputError("链接无效")

    exit_code = main(
        ["--input", "invalid"],
        workflow_runner=failing_runner,
    )

    captured = capsys.readouterr()  # type: ignore[attr-defined]
    assert exit_code == 1
    assert captured.out == ""
    assert captured.err == "错误: 链接无效\n"
    assert "Traceback" not in captured.err
