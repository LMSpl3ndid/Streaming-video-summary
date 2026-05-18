#!/usr/bin/env python3

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from common import OutputBundle, derive_video_id, read_json, write_json
from download_video import run_download
from extract_audio import extract_audio
from prepare_summary_input import (
    build_summary_prompt,
    render_transcript_markdown,
    write_transcript_json,
)
from transcribe import parse_segments, transcribe_audio


def detect_input_kind(input_value: str) -> str:
    if input_value.startswith(("http://", "https://")):
        return "url"

    source = Path(input_value).expanduser()
    if source.exists() and source.is_file():
        return "file"

    raise ValueError(f"无法识别输入类型: {input_value}")


def build_output_bundle(output_root: Path, video_id: str) -> OutputBundle:
    root = output_root / video_id
    artifacts_dir = root / "artifacts"
    return OutputBundle(
        root=root,
        transcript_md=root / "transcript.md",
        summary_md=root / "summary.md",
        artifacts_dir=artifacts_dir,
        metadata_json=artifacts_dir / "metadata.json",
        audio_wav=artifacts_dir / "audio.wav",
        transcript_json=artifacts_dir / "transcript.json",
        summary_json=artifacts_dir / "summary.json",
        summary_input_md=artifacts_dir / "summary-input.md",
    )


def _title_from_metadata(metadata: dict[str, Any], fallback: str) -> str:
    title = metadata.get("title")
    if isinstance(title, str) and title.strip():
        return title.strip()
    return fallback


def run_pipeline(
    input_value: str,
    output_root: Path,
    cookie_file: Path | None = None,
    device: str = "auto",
) -> OutputBundle:
    kind = detect_input_kind(input_value)
    video_id = derive_video_id(input_value, kind)
    bundle = build_output_bundle(output_root, video_id)
    bundle.ensure_dirs()

    if kind == "url":
        download = run_download(input_value, bundle.artifacts_dir, cookie_file)
        source_media = download.source_media
        metadata = read_json(download.metadata_json)
        title = _title_from_metadata(metadata, video_id)
        source_label = input_value
    else:
        source_media = Path(input_value).expanduser().resolve()
        metadata = {
            "input_kind": "file",
            "source_path": str(source_media),
            "title": source_media.stem,
        }
        write_json(bundle.metadata_json, metadata)
        title = source_media.stem
        source_label = str(source_media)

    extract_audio(source_media, bundle.audio_wav)
    raw_result = transcribe_audio(bundle.audio_wav, device=device)
    segments = parse_segments(raw_result)

    transcript_markdown = render_transcript_markdown(
        title=title,
        source_label=source_label,
        segments=segments,
    )
    bundle.transcript_md.write_text(transcript_markdown, encoding="utf-8")
    write_transcript_json(
        bundle.transcript_json,
        title=title,
        source_label=source_label,
        segments=segments,
    )
    bundle.summary_input_md.write_text(
        build_summary_prompt(title=title, transcript_markdown=transcript_markdown),
        encoding="utf-8",
    )

    return bundle


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Download a Bilibili video, transcribe it with SenseVoiceSmall, and prepare Codex summary input.",
    )
    parser.add_argument("--input", required=True, help="Bilibili URL or local video path")
    parser.add_argument(
        "--output-root",
        default=str(Path(__file__).resolve().parents[1] / "outputs"),
        help="Root directory for per-video outputs",
    )
    parser.add_argument("--cookie-file", help="Optional Netscape cookie file for yt-dlp")
    parser.add_argument(
        "--device",
        default="auto",
        help="FunASR device, defaults to auto (cuda -> mps -> cpu)",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    bundle = run_pipeline(
        input_value=args.input,
        output_root=Path(args.output_root).expanduser().resolve(),
        cookie_file=Path(args.cookie_file).expanduser().resolve() if args.cookie_file else None,
        device=args.device,
    )
    print(f"Transcript written to: {bundle.transcript_md}")
    print(f"Summary prompt written to: {bundle.summary_input_md}")
    print("Next step: ask Codex to read the transcript and summary prompt, then write summary.md and artifacts/summary.json.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
