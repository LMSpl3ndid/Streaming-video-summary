# Setup

This skill supports both `macOS` and `Windows`.

The transcription device now defaults to `auto`, which resolves in this order:

1. `cuda`
2. `mps`
3. `cpu`

## System Dependencies

Install the command-line tools first.

### macOS

```bash
brew install yt-dlp ffmpeg
```

### Windows

Using `winget`:

```powershell
winget install yt-dlp.yt-dlp
winget install Gyan.FFmpeg
```

Using `choco`:

```powershell
choco install yt-dlp ffmpeg
```

Check they exist:

```bash
yt-dlp --version
ffmpeg -version
```

## Python Environment

Recommended setup with `uv`:

```bash
cd bilibili-video-summary
uv venv
uv pip install funasr modelscope torch torchaudio
```

Activate the environment:

macOS:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

If `uv` is unavailable, plain `python3 -m venv .venv` also works.

## FunASR Notes

The transcription script expects:

- `funasr`
- `modelscope`
- `torch`
- `torchaudio`

The default model is:

- `iic/SenseVoiceSmall`

The first run may download model files from the network. After that, transcription can run locally as long as the model cache is still present.

## Device Check

You can inspect available accelerators manually.

Check CUDA:

```bash
python3 -c "import torch; print(torch.cuda.is_available())"
```

Check MPS:

```bash
python3 -c "import torch; print(torch.backends.mps.is_available())"
```

If neither backend is available, the skill will fall back to CPU automatically. You can also force a device explicitly:

```bash
python3 scripts/run_pipeline.py --input "<input>" --device cpu
```
