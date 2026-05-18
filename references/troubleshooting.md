# Troubleshooting

## `yt-dlp` not found

Install it first:

macOS:

```bash
brew install yt-dlp
```

Windows:

```powershell
winget install yt-dlp.yt-dlp
```

or with `pip`:

```bash
pip install -U yt-dlp
```

## `ffmpeg` not found

Install it:

macOS:

```bash
brew install ffmpeg
```

Windows:

```powershell
winget install Gyan.FFmpeg
```

## Download fails for a members-only or login-gated video

Pass a cookie file:

```bash
python3 scripts/run_pipeline.py --input "<bilibili-url>" --cookie-file "<cookies.txt>"
```

This skill only reserves cookie support. It does not manage browser cookie export for you.

## FunASR import fails

The Python environment is incomplete. Recheck `references/setup.md` and install:

- `funasr`
- `modelscope`
- `torch`
- `torchaudio`

## No accelerator is available

Fallback to CPU:

```bash
python3 scripts/run_pipeline.py --input "<input>" --device cpu
```

## Transcription result has no timestamps

Stop and report it. This skill expects timestamped segments and does not silently downgrade to plain text-only transcripts.

## No `summary.md` after the local pipeline

That is expected if only `run_pipeline.py` was executed manually. The local script prepares:

- `transcript.md`
- `artifacts/transcript.json`
- `artifacts/summary-input.md`

The final summary files are written by Codex after it reads the prepared transcript and summary prompt.
