---
name: bilibili-video-summary
description: Use this skill when you need to download a Bilibili video or process a local video file, transcribe it locally with FunASR SenseVoiceSmall on macOS, and have Codex turn the transcript into Chinese structured notes.
---

# Bilibili Video Summary

## Overview

This skill handles a single-video pipeline for Bilibili or local video files:

1. Download the source video when the input is a Bilibili URL
2. Extract a 16 kHz mono WAV with `ffmpeg`
3. Transcribe locally with `FunASR + SenseVoiceSmall`
4. Produce a readable `transcript.md` plus structured transcript data
5. Use the generated summary prompt to write `summary.md` and `artifacts/summary.json`

Use this skill for one-off video note taking, lecture summarization, and Chinese knowledge-video workflows. Do not use it for playlists, OCR subtitles, diarization, or fully offline summarization.

## When To Use It

Trigger this skill when the user asks for things like:

- "下载这个 B 站视频并总结"
- "把这个 B 站链接转成文字稿和笔记"
- "把这个本地视频转写后整理成中文笔记"
- "对这个 B 站视频做 transcript 和 structured notes"

Inputs supported in v1:

- One Bilibili video URL
- One local video file path

## Workflow

### 1. Preflight

Before running anything substantial:

- Confirm the input is either a Bilibili URL or an existing local file
- Read `references/setup.md` if dependencies may be missing
- If the user mentions login-only content, expect to pass a cookie file

### 2. Run The Local Pipeline

From the skill directory, run:

```bash
python3 scripts/run_pipeline.py --input "<url-or-local-path>"
```

Optional authenticated download:

```bash
python3 scripts/run_pipeline.py --input "<bilibili-url>" --cookie-file "<cookies.txt>"
```

Default behavior:

- Output root is `outputs/`
- Device is `auto` and resolves as `cuda -> mps -> cpu`
- URL input uses `yt-dlp`
- Local file input skips download

### 3. Inspect Generated Files

After the pipeline completes, use these files:

- `outputs/<video-id>/transcript.md`
- `outputs/<video-id>/artifacts/transcript.json`
- `outputs/<video-id>/artifacts/summary-input.md`

Expected output layout:

```text
outputs/
  <video-id>/
    transcript.md
    summary.md
    artifacts/
      metadata.json
      audio.wav
      transcript.json
      summary-input.md
      summary.json
```

`summary.md` and `artifacts/summary.json` are completed by Codex in the next step.

### 4. Produce The Final Summary

Read:

- `transcript.md`
- `artifacts/summary-input.md`
- `references/summary-template.md`

Then write:

- `summary.md`
- `artifacts/summary.json`

Rules for the final summary:

- Always output Chinese
- Follow the fixed structure from `references/summary-template.md`
- Do not invent facts beyond the transcript
- If the transcript is ambiguous or incomplete, say so explicitly

### 5. Failure Handling

If the pipeline fails:

- Missing `yt-dlp` or `ffmpeg`: read `references/setup.md`
- Download failure or cookie issues: read `references/troubleshooting.md`
- FunASR import/model failure: read `references/setup.md`
- Missing timestamps in ASR output: stop and report the issue; v1 requires timestamps

## Implementation Notes

- Keep this skill focused on one video at a time
- Prefer the existing scripts over rewriting shell logic inline
- `SenseVoiceSmall` is the default model for this skill
- Summarization is done by Codex in-session, not by a local LLM

## References

- Setup and dependencies: `references/setup.md`
- Summary output contract: `references/summary-template.md`
- Common failures and recovery: `references/troubleshooting.md`
