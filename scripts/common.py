#!/usr/bin/env python3

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class TranscriptSegment:
    start_ms: int
    end_ms: int
    text: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class OutputBundle:
    root: Path
    transcript_md: Path
    summary_md: Path
    artifacts_dir: Path
    metadata_json: Path
    audio_wav: Path
    transcript_json: Path
    summary_json: Path
    summary_input_md: Path

    def ensure_dirs(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)


def sanitize_video_id(raw: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", raw).strip("-._")
    return cleaned or "video"


def extract_bilibili_video_id(url: str) -> str | None:
    match = re.search(r"/video/([A-Za-z0-9]+)", url)
    if match:
        return match.group(1)
    return None


def derive_video_id(input_value: str, kind: str) -> str:
    if kind == "url":
        video_id = extract_bilibili_video_id(input_value)
        if video_id:
            return video_id
        return sanitize_video_id(input_value.rsplit("/", 1)[-1] or "bilibili-video")

    source = Path(input_value).expanduser().resolve()
    return sanitize_video_id(source.stem)


def normalize_text(text: str) -> str:
    return " ".join(text.split())


def format_hhmmss(milliseconds: int) -> str:
    total_seconds = max(0, int(milliseconds / 1000))
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def write_json(path: Path, data: Any) -> None:
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))
