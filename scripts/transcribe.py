#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from common import TranscriptSegment, normalize_text


class MissingTimestampError(RuntimeError):
    pass


def resolve_device(device: str | None, torch_module: Any | None = None) -> str:
    if device and device != "auto":
        return device

    if torch_module is None:
        try:
            import torch as torch_module  # type: ignore[no-redef]
        except ImportError:
            return "cpu"

    cuda = getattr(torch_module, "cuda", None)
    if cuda and callable(getattr(cuda, "is_available", None)) and cuda.is_available():
        return "cuda"

    backends = getattr(torch_module, "backends", None)
    mps = getattr(backends, "mps", None) if backends else None
    if mps and callable(getattr(mps, "is_available", None)) and mps.is_available():
        return "mps"

    return "cpu"


def _postprocess_text(text: str) -> str:
    cleaned = normalize_text(text)
    try:
        from funasr.utils.postprocess_utils import rich_transcription_postprocess
    except ImportError:
        return cleaned

    return normalize_text(rich_transcription_postprocess(cleaned))


def _extract_timestamp_pair(entry: dict[str, Any]) -> tuple[int, int] | None:
    if "start" in entry and "end" in entry:
        return int(entry["start"]), int(entry["end"])
    if "start_ms" in entry and "end_ms" in entry:
        return int(entry["start_ms"]), int(entry["end_ms"])

    timestamps = entry.get("timestamp") or entry.get("timestamps")
    if isinstance(timestamps, list) and timestamps:
        first = timestamps[0]
        last = timestamps[-1]
        if isinstance(first, list) and isinstance(last, list) and len(first) >= 2 and len(last) >= 2:
            return int(first[0]), int(last[1])
    return None


def _iter_result_items(raw_result: Any) -> Iterable[dict[str, Any]]:
    if isinstance(raw_result, list):
        for item in raw_result:
            if isinstance(item, dict):
                yield item
        return
    if isinstance(raw_result, dict):
        yield raw_result
        return
    raise MissingTimestampError(f"无法解析的转写结果类型: {type(raw_result).__name__}")


def parse_segments(raw_result: Any) -> list[TranscriptSegment]:
    segments: list[TranscriptSegment] = []

    for item in _iter_result_items(raw_result):
        sentence_info = item.get("sentence_info")
        if not isinstance(sentence_info, list):
            continue

        for sentence in sentence_info:
            if not isinstance(sentence, dict):
                continue
            timestamp_pair = _extract_timestamp_pair(sentence)
            text = _postprocess_text(str(sentence.get("text", "")))
            if not timestamp_pair or not text:
                continue
            start_ms, end_ms = timestamp_pair
            segments.append(
                TranscriptSegment(start_ms=start_ms, end_ms=end_ms, text=text)
            )

    if not segments:
        raise MissingTimestampError(
            "转写结果中没有可用的分段时间戳。当前 skill 首版要求保留时间戳。"
        )

    return sorted(segments, key=lambda item: (item.start_ms, item.end_ms))


def transcribe_audio(
    audio_wav: Path,
    device: str = "auto",
    model_name: str = "iic/SenseVoiceSmall",
) -> Any:
    try:
        from funasr import AutoModel
    except ImportError as exc:
        raise RuntimeError(
            "未安装 FunASR。请参考 references/setup.md 安装 funasr、torch 和 modelscope。"
        ) from exc

    model = AutoModel(
        model=model_name,
        vad_model="fsmn-vad",
        vad_kwargs={"max_single_segment_time": 30000},
        device=resolve_device(device),
        trust_remote_code=True,
    )
    return model.generate(
        input=str(audio_wav),
        language="auto",
        use_itn=True,
        batch_size_s=60,
    )


if __name__ == "__main__":
    raise SystemExit("请通过 run_pipeline.py 调用该脚本。")
