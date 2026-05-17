---
name: chattts-setup
description: ChatTTS local install + macOS gotchas — torch version, MPS fallback, HF mirror, audio backend
tags: chattts, install, setup, macos, mps, torch
---

# ChatTTS local setup

The included `scripts/tts_chattts.py` runs ChatTTS locally with MPS acceleration on Apple Silicon. First-run downloads ~1GB of models.

## Install

```bash
# DO NOT `pip install ChatTTS` — that package is stale and incompatible.
# ALWAYS install from git:
pip3 install --user git+https://github.com/2noise/ChatTTS

# Then ensure torch ≥ 2.2 (transformers >= 4.41 requires register_pytree_node)
pip3 install --user --upgrade 'torch>=2.2' 'torchaudio>=2.2'

# scipy + numpy are pulled in by ChatTTS deps, but verify
python3 -c "import ChatTTS, scipy.io.wavfile, numpy, torch; print('torch', torch.__version__)"
```

Or in one shot using the bundled requirements file:

```bash
pip3 install --user -r ~/.claude/skills/remotion-with-voiceover/scripts/requirements.txt
```

## Why torch ≥ 2.2

`transformers ≥ 4.41` (transitively pulled in by ChatTTS) calls `torch.utils._pytree.register_pytree_node`, added in torch 2.2. Older torch will fail at import with:

```
AttributeError: module 'torch.utils._pytree' has no attribute 'register_pytree_node'
```

## Why scipy.io.wavfile (not torchaudio.save)

torchaudio 2.5+ on macOS doesn't bundle a default audio backend (no soundfile / sox built-in). Calling `torchaudio.save(path, ...)` fails with:

```
RuntimeError: Couldn't find appropriate backend to handle uri ... and format None.
```

Two fixes: install `soundfile` (`pip install soundfile`) **or** use `scipy.io.wavfile.write` directly. This skill uses scipy — no extra dependency.

## Environment variables (set by `tts_chattts.py`)

```bash
HF_ENDPOINT=https://hf-mirror.com           # CN-friendly HuggingFace mirror for model downloads
PYTORCH_ENABLE_MPS_FALLBACK=1               # Fall back to CPU for ops MPS lacks
```

`tts_chattts.py` sets both via `os.environ.setdefault(...)` — overridable from the shell if needed.

## Voice consistency across scenes

ChatTTS samples a random speaker embedding by default. To keep voice consistent across all scenes of a video, use the same `--seed` for every chattts scene:

```python
torch.manual_seed(seed)
spk = chat.sample_random_speaker()    # deterministic given the seed
```

Different seeds → different speakers (useful if you want different voices for different "characters").

Recommended convention: pick a seed at the start of a project, put it in every chattts scene's `seed` field in scenes.json. Try a few seeds and pick one you like before committing to a render.

## Performance ballpark

| Hardware | Speed (rough) | First-run download |
|---|---|---|
| M5 Pro 24GB (verified) | ~0.5× realtime | ~1GB (3–10 min via hf-mirror) |
| M2 16GB | ~1–1.5× realtime | same |

Model files cache to `./asset/` of the cwd by default — **not** to `~/.cache/huggingface/`. The skill's orchestrator runs from the user's Remotion project root, so the cache lands in the project. Consider adding `/asset/` to `.gitignore`.

## Common errors

| Symptom | Fix |
|---|---|
| `register_pytree_node` AttributeError | Upgrade torch ≥ 2.2 |
| `Couldn't find appropriate backend` on save | Use scipy (this skill does) or install `soundfile` |
| `aten::xxx not supported on MPS` | Set `PYTORCH_ENABLE_MPS_FALLBACK=1` (already set by the script) |
| Hangs at `Loading model` | First-run model download via huggingface.co (blocked in CN) — confirm `HF_ENDPOINT=https://hf-mirror.com` is set |
| `ImportError: cannot import name 'ChatTTS'` | Wrong package — install from git (see "Install" above) |
