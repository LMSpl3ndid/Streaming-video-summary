#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path

from common import TranscriptSegment, format_hhmmss, normalize_text, write_json


def render_transcript_markdown(
    title: str,
    source_label: str,
    segments: list[TranscriptSegment],
) -> str:
    lines = [
        f"# {title}",
        "",
        f"来源：{source_label}",
        "",
        "## 转写整理稿",
        "",
    ]
    for segment in segments:
        lines.append(
            f"[{format_hhmmss(segment.start_ms)} - {format_hhmmss(segment.end_ms)}] "
            f"{normalize_text(segment.text)}"
        )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_summary_prompt(title: str, transcript_markdown: str) -> str:
    return (
        f"请基于下面的文字稿，为《{title}》输出总结。请用中文输出结构化笔记。\n\n"
        "要求：\n"
        "1. 只根据文字稿内容总结，不要虚构额外信息。\n"
        "2. 用中文输出，措辞简洁、信息密度高。\n"
        "3. 按以下固定结构组织：核心主题、关键要点、重要细节、术语/名词。\n"
        "4. 如果原稿信息不足，就明确写“原稿未说明”。\n"
        "5. 关键要点尽量按主题归并，不要逐句复述。\n\n"
        "输出格式：\n"
        "# 视频总结\n"
        "## 核心主题\n"
        "## 关键要点\n"
        "## 重要细节\n"
        "## 术语/名词\n\n"
        "以下是文字稿：\n\n"
        f"{transcript_markdown}"
    )


def write_transcript_json(
    path: Path,
    title: str,
    source_label: str,
    segments: list[TranscriptSegment],
) -> None:
    write_json(
        path,
        {
            "title": title,
            "source": source_label,
            "segments": [segment.to_dict() for segment in segments],
        },
    )


if __name__ == "__main__":
    raise SystemExit("请通过 run_pipeline.py 调用该脚本。")
