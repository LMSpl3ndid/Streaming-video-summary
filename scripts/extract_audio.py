#!/usr/bin/env python3

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def build_ffmpeg_command(source_media: Path, audio_wav: Path) -> list[str]:
    return [
        "ffmpeg",
        "-y",
        "-i",
        str(source_media),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        str(audio_wav),
    ]


def extract_audio(source_media: Path, audio_wav: Path) -> None:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("未找到 ffmpeg。请先安装它，例如使用系统包管理器安装 ffmpeg。")

    command = build_ffmpeg_command(source_media, audio_wav)
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(
            "ffmpeg 提取音频失败。\n"
            f"命令: {' '.join(command)}\n"
            f"stderr:\n{result.stderr.strip()}"
        )


if __name__ == "__main__":
    raise SystemExit("请通过 run_pipeline.py 调用该脚本。")
