---
name: indextts-setup
description: IndexTTS-2 setup — git lfs clone, uv sync, checkpoint download, env vars
tags: indextts, install, setup, uv, voice-cloning, emotion
---

# IndexTTS-2 setup

IndexTTS-2 is the heaviest of the three providers but also the highest quality, with zero-shot voice cloning and emotion control. **Always** uses a reference audio (unlike chattts seed-based sampling).

## Why heavier than ChatTTS

- Not pip-installable — ships as a repo with `uv`-managed venv
- ~5GB checkpoints (vs ~1GB for ChatTTS)
- Recommends NVIDIA CUDA 12.8+ for speed; runs on Apple Silicon via MPS / CPU but slower

If you don't need cloning quality or emotion, prefer `chattts`. If you don't need either and you're code-mixing CN/EN, prefer `voxcpm`.

## One-time setup

```bash
# 1. Install uv (only package manager IndexTTS supports — pip / conda will break)
pip install -U uv
#   or `brew install uv` on macOS

# 2. Ensure git-lfs is installed and enabled
brew install git-lfs    # macOS; on Linux use apt/yum
git lfs install

# 3. Clone the repo (anywhere — remember the path, you'll set INDEXTTS_REPO to it)
git clone https://github.com/index-tts/index-tts.git ~/repos/index-tts
cd ~/repos/index-tts
git lfs pull

# 4. Install deps. The --default-index avoids the slow default pypi for CN networks.
#    macOS users: DO NOT use --all-extras — deepspeed fails to build on Apple Silicon
#    (ModuleNotFoundError: No module named 'setuptools' during deepspeed build).
#    Skill scripts don't need webui or deepspeed; vanilla `uv sync` is enough.
uv sync --default-index "https://mirrors.aliyun.com/pypi/simple"
# Linux/CUDA users who want DeepSpeed acceleration:
#   uv sync --all-extras --default-index "https://mirrors.aliyun.com/pypi/simple"
# WebUI only (no deepspeed):
#   uv sync --extra webui --default-index "https://mirrors.aliyun.com/pypi/simple"

# 5. Download checkpoints (~5GB).
#    Modelscope is more reliable from CN networks (hf CLI sometimes ignores HF_ENDPOINT):
uv tool install modelscope
modelscope download --model IndexTeam/IndexTTS-2 --local_dir checkpoints
# Or via hf CLI (may need HTTPS_PROXY if hf-mirror is incomplete):
#   uv tool install "huggingface-hub[cli,hf_xet]"
#   HF_ENDPOINT=https://hf-mirror.com hf download IndexTeam/IndexTTS-2 --local-dir=checkpoints

# 6. Sanity check GPU detection (optional)
uv run tools/gpu_check.py

# 7. Set the env vars the skill orchestrator + IndexTTS itself read
export INDEXTTS_REPO="$HOME/repos/index-tts"
export HTTPS_PROXY="http://127.0.0.1:7890"   # required — see "Network gotchas" below
export HTTP_PROXY="http://127.0.0.1:7890"
# add to ~/.zshrc / ~/.bashrc to persist
```

`INDEXTTS_CHECKPOINTS` defaults to `$INDEXTTS_REPO/checkpoints`. Override only if you put checkpoints elsewhere.

## Network gotchas

IndexTTS-2 pulls **additional sub-models at first inference** beyond the 5GB main checkpoints:

- `facebook/w2v-bert-2.0` (feature extractor)
- `nvidia/bigvgan_v2_22khz_80band_256x` (vocoder)
- `amphion/MaskGCT` (semantic codec)
- `funasr/campplus` (speaker encoder)

These cache to `<INDEXTTS_REPO>/checkpoints/hf_cache/` after first run.

**`HF_ENDPOINT=https://hf-mirror.com` does NOT work** for these — hf-mirror is incomplete. You must let `transformers` talk to real `huggingface.co` via your local proxy:

```bash
unset HF_ENDPOINT             # or don't export it
export HTTPS_PROXY="http://127.0.0.1:7890"
export HTTP_PROXY="http://127.0.0.1:7890"
```

The skill orchestrator passes `HTTPS_PROXY` through to `uv run`, so as long as it's exported in your shell, indextts scenes will be able to download the sub-models.

After first inference (~+500MB cached) you can drop `HTTPS_PROXY` for future runs, but keeping it set doesn't hurt.

## How the skill invokes IndexTTS

The orchestrator runs:

```bash
uv run --project "$INDEXTTS_REPO" python <skill>/scripts/tts_indextts.py \
  --text "..." --out "out.wav" --reference "voice.wav"
```

`uv run --project` activates the indextts repo's venv, then runs `python` against the skill's script. The script `sys.path.insert(0, $INDEXTTS_REPO)` so `from indextts.infer_v2 import IndexTTS2` resolves.

## Scene config additions

For `indextts` scenes, `reference_audio` is **required** (no fallback). Optional fields:

```json
{
  "id": "scene-01",
  "text": "...",
  "provider": "indextts",
  "reference_audio": "public/reference/host.wav",
  "emo_text": "你吓死我了！",
  "emo_alpha": 0.6
}
```

| Field | Purpose | Notes |
|---|---|---|
| `reference_audio` | Speaker timbre | Required. Same file across scenes = same voice. 10–30s clean speech ideal. |
| `emo_audio` | Emotion reference (mutually exclusive with `emo_text`) | E.g. a clip of sad voice → script speaks in sad emotion |
| `emo_text` | Auto-derive emotion from text description | E.g. "you scared me!" → fear |
| `emo_alpha` | Emotion strength 0–1 | Default 1.0 with `emo_audio`; suggest 0.6 with `emo_text` for naturalness |

You can't set both `emo_text` and `emo_audio` — pick one (the script errors out if both).

## Mac performance notes

IndexTTS-2 docs are CUDA-centric. On Apple Silicon:

- `--use-fp16` / `--use-cuda-kernel` / `--use-deepspeed`: leave all OFF (script defaults). They're CUDA features.
- Expect 1.5–3× realtime on M5 Pro 24GB; ~3–5× on M2 16GB.
- First inference takes longer (model warm-up) — subsequent ones faster.
- If you see `aten::xxx not supported on MPS`, set `PYTORCH_ENABLE_MPS_FALLBACK=1` before running.

## Disk usage

| Item | Size |
|---|---|
| index-tts repo (with lfs) | ~200MB |
| `uv` venv | ~3GB (torch + cuda libs + transformers) |
| checkpoints | ~5GB |
| **Total** | **~8GB** one-time |

This is the most expensive provider to host. If disk is tight, stick with chattts.

## Common errors

| Symptom | Fix |
|---|---|
| `INDEXTTS_REPO env var not set` | Export it (step 7 above) |
| `error: index-tts repo not found / incomplete` | Wrong path, or you forgot `git lfs pull` |
| `checkpoints missing at ...` | Run step 5 |
| `from indextts.infer_v2 import IndexTTS2` ImportError | Run via `uv run --project`, not bare `python` |
| `aten::... not supported on MPS` | `export PYTORCH_ENABLE_MPS_FALLBACK=1` |
| `CalledProcessError: uv: command not found` | Install uv (step 1) |
| Hangs on first inference for >2 min | Normal — model warm-up + auxiliary HF downloads. Confirm `HF_ENDPOINT=https://hf-mirror.com` set for CN networks. |

## When NOT to use indextts

- You don't have a reference audio (use chattts seed-based instead)
- Your machine has <16GB RAM (will swap badly)
- You're doing rapid iteration and per-scene latency matters more than quality
- Mixed CN/EN is fine — both other providers handle it OK, no need for indextts
