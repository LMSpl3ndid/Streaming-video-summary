#!/usr/bin/env python3

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from common import write_json


@dataclass(frozen=True)
class DownloadResult:
    source_media: Path
    metadata_json: Path


def build_yt_dlp_command(
    url: str,
    artifacts_dir: Path,
    cookie_file: Path | None,
) -> list[str]:
    output_template = artifacts_dir / "source.%(ext)s"
    command = [
        "yt-dlp",
        "--no-progress",
        "--no-playlist",
        "--write-info-json",
        "--output",
        str(output_template),
        "--print",
        "after_move:filepath",
    ]
    if cookie_file:
        command.extend(["--cookies", str(cookie_file)])
    command.append(url)
    return command


def _ensure_yt_dlp_exists() -> None:
    if shutil.which("yt-dlp"):
        return
    raise RuntimeError(
        "未找到 yt-dlp。请先安装它，例如使用包管理器或 `pip install -U yt-dlp`。"
    )


def _parse_source_path(stdout: str) -> Path:
    for line in reversed(stdout.splitlines()):
        candidate = line.strip()
        if candidate:
            return Path(candidate).expanduser().resolve()
    raise RuntimeError("yt-dlp 未返回最终下载路径。")


def run_download(url: str, artifacts_dir: Path, cookie_file: Path | None) -> DownloadResult:
    _ensure_yt_dlp_exists()
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    command = build_yt_dlp_command(url, artifacts_dir, cookie_file)
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(
            "yt-dlp 下载失败。\n"
            f"命令: {' '.join(command)}\n"
            f"stderr:\n{result.stderr.strip()}"
        )

    source_media = _parse_source_path(result.stdout)
    metadata_source = artifacts_dir / "source.info.json"
    metadata_json = artifacts_dir / "metadata.json"
    if metadata_source.exists():
        metadata_source.replace(metadata_json)
    elif not metadata_json.exists():
        write_json(
            metadata_json,
            {
                "source_url": url,
                "warning": "yt-dlp 未输出 info json，已写入最小元数据。",
            },
        )

    return DownloadResult(source_media=source_media, metadata_json=metadata_json)


if __name__ == "__main__":
    raise SystemExit("请通过 run_pipeline.py 调用该脚本。")
