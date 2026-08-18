"""三平台口播逐字稿提取命令行入口。"""

from __future__ import annotations

import argparse
import sys


def _configure_console_encoding() -> None:
    """在 Windows 命令行中优先使用 UTF-8 输出。"""

    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass


def build_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器。"""

    parser = argparse.ArgumentParser(description="提取抖音、视频号或小红书视频逐字稿")
    parser.add_argument("--input", required=False, help="分享文案或视频链接")
    parser.add_argument("--output", help="逐字稿输出路径")
    return parser


def main() -> int:
    """运行尚未实现的命令行骨架。"""

    _configure_console_encoding()
    parser = build_parser()
    parser.parse_args()
    print("项目骨架已创建，媒体解析与语音识别功能尚未实现。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
