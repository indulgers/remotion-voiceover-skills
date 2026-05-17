---
name: remotion-voiceover-indextts
description: "Triggers: 'indextts remotion', 'indextts video', 'remotion 高质量配音', 'remotion 声音克隆', 'voice clone remotion', 'remotion 情绪配音', 'emotional tts remotion', '本地最高质量 tts 视频', 'bilibili tts remotion'. Use when adding IndexTTS-2 (local, top-tier quality, zero-shot voice cloning, emotion control, multilingual) voiceover to a Remotion composition. Heavy setup (~8GB disk, uv, git lfs). On Apple Silicon: RTF ~5–30, so slow but works; CUDA strongly recommended for production."
metadata:
  tags: remotion, voiceover, tts, indextts, video, audio, voice-cloning, emotion, multilingual
---

## Iron Law

EVERY scene must specify `reference_audio`. IndexTTS-2 is zero-shot — there is no built-in voice; the model clones from the reference every call. Use the **same** `reference_audio` across all scenes of one video, otherwise the voice will switch mid-video. The reference should be 10–30s of clean speech in the timbre you want.

## When to use

Use when:
- You want **the highest quality** open-source Chinese/English TTS available
- You want **zero-shot voice cloning** from a short reference audio (10–30s)
- You want **emotion control** (text-guided or audio-guided)
- You're OK with heavy setup (~8GB disk, uv, git lfs, ~10–20 min first time)
- You're on CUDA, or you're on Apple Silicon and willing to wait ~5 min per 10s of audio

**Don't use for**:
- Quick iteration on a Mac — chattts is 50× faster — try `remotion-voiceover-chattts` first
- Throwaway demos — the setup cost outweighs the quality gain
- Cloud-only environments without disk space — try `remotion-voiceover-voxcpm` (cloud + lighter cloning)

## Workflow checklist

1. ⚠️ **REQUIRED** First-time only: install IndexTTS-2 — see `references/indextts-setup.md`. ~15 min, ~8GB.
2. ⚠️ **REQUIRED** Export `INDEXTTS_REPO` and `HTTPS_PROXY` (proxy is needed for sub-model downloads on first inference)
3. ⚠️ **REQUIRED** Confirm Remotion project exists; if not: `npx create-video@latest --yes --blank --no-tailwind <name>`
4. ⚠️ **REQUIRED** Place a reference audio at `public/reference/host.wav` (10–30s clean speech)
5. Author `scenes.json` — every scene needs `text` + `reference_audio` pointing to your reference; see `references/script-to-scenes.md`. **English brand names OK in spoken text** (IndexTTS is multilingual).
6. (Optional) For emotion control, add `emo_text` or `emo_audio` — see `references/emotion-control.md`
7. Generate audio: `python3 <skill>/scripts/generate_voiceover.py scenes.json --composition-id <id>`
8. Wire `calculateMetadata` in `src/Root.tsx` — see `references/remotion-integration.md`, or copy `references/templates/voiceover-root.example.tsx`
9. ⛔ **BLOCKING** Smoke test: `npx remotion still <id> --frame=30`
10. Render: `npx remotion render <id> --output=<file>.mp4`

## Scene config format

Minimum `scenes.json`:

```json
[
  {
    "id": "scene-01-intro",
    "text": "Hello everyone, today we're going to talk about IndexTTS.",
    "reference_audio": "public/reference/host.wav"
  },
  {
    "id": "scene-02-emotional",
    "text": "快躲起来！是他要来了！",
    "reference_audio": "public/reference/host.wav",
    "emo_text": "你吓死我了！",
    "emo_alpha": 0.6
  }
]
```

| Field | Type | Required | Default | Notes |
|---|---|---|---|---|
| `id` | string | yes | — | `scene-NN-purpose` convention |
| `text` | string | yes | — | CN / EN / mixed all fine. ~100 chars max for natural pacing. |
| `reference_audio` | string (path) | **yes** | — | Speaker timbre source. Use same path for all scenes for voice consistency. |
| `emo_text` | string | no | — | Emotion-guiding text (auto-derive emotion). Mutually exclusive with `emo_audio`. Pair with `emo_alpha: 0.6`. |
| `emo_audio` | string (path) | no | — | Emotion reference audio. Mutually exclusive with `emo_text`. |
| `emo_alpha` | float 0–1 | no | 1.0 (audio) / 0.6 (text) | Emotion strength. |
| `title`, `bullets` | string / string[] | no | — | Visual (template uses them); audio gen ignores. |

See `references/scene-format.md` for full table + worked examples. Emotion details in `references/emotion-control.md`.

## Provider quick reference

| | Detail |
|---|---|
| Output | `.wav` (22kHz, mono PCM 16-bit) |
| First-run cost | ~8GB total (repo + uv venv + 5GB checkpoints) + ~500MB sub-models on first inference |
| Per-scene cost (Mac MPS) | **~90–115s for 12s audio** — RTF ~5 on long text, ~30 on short. CUDA + DeepSpeed: ~RTF 1. |
| Voice cloning | ✅ **Required** — zero-shot from `reference_audio` |
| Emotion control | ✅ text-guided or audio-guided |
| English support | ✅ Multilingual |
| Needs network | First inference downloads sub-models (`facebook/w2v-bert-2.0`, `nvidia/bigvgan_v2`, `amphion/MaskGCT`, `funasr/campplus`). `HTTPS_PROXY` required for CN networks; `HF_ENDPOINT=hf-mirror` is INCOMPLETE for these. |

## Quick start

```bash
# One-time setup — see references/indextts-setup.md for details
git clone https://github.com/index-tts/index-tts.git ~/repos/index-tts
cd ~/repos/index-tts && git lfs pull
uv sync --default-index "https://mirrors.aliyun.com/pypi/simple"
uv tool install modelscope
modelscope download --model IndexTeam/IndexTTS-2 --local_dir checkpoints
export INDEXTTS_REPO="$HOME/repos/index-tts"
export HTTPS_PROXY="http://127.0.0.1:7890"
export HTTP_PROXY="http://127.0.0.1:7890"

# Per-project
npx create-video@latest --yes --blank --no-tailwind my-talk && cd my-talk
pnpm install
pnpm add mediabunny

cp ~/.claude/skills/remotion-voiceover-indextts/references/templates/scenes.example.json scenes.json
cp ~/.claude/skills/remotion-voiceover-indextts/references/templates/voiceover-root.example.tsx src/Root.tsx
mkdir -p public/reference
cp /path/to/your/voice-sample.wav public/reference/host.wav   # 10–30s clean speech

python3 ~/.claude/skills/remotion-voiceover-indextts/scripts/generate_voiceover.py scenes.json --composition-id TtsPick
npx remotion render TtsPick --output=out.mp4
```

## Anti-patterns

- ❌ Scene without `reference_audio` — orchestrator fails fast
- ❌ Different `reference_audio` per scene without intent — voice will switch
- ❌ Both `emo_text` and `emo_audio` on the same scene — they're mutually exclusive (script errors out)
- ❌ `emo_alpha` outside [0.0, 1.0] — clamped or rejected by IndexTTS
- ❌ `--use-fp16` / `--use-cuda-kernel` on Mac — those are CUDA-only flags; leave OFF
- ❌ Generating audio inside React render — pre-generate to `public/`
- ❌ Trusting `HF_ENDPOINT=hf-mirror.com` for first inference — incomplete for sub-models, must use HTTPS_PROXY + real HF

## References

- `references/indextts-setup.md` — git lfs, uv, modelscope, env vars, network gotchas
- `references/scene-format.md` — full scene schema
- `references/script-to-scenes.md` — splitting rules (multilingual; English brand names OK)
- `references/emotion-control.md` — emo_text vs emo_audio vs emo_alpha (IndexTTS-specific)
- `references/remotion-integration.md` — `calculateMetadata` wiring + `<Audio>` patterns
- `references/templates/` — runnable 5-scene "TTS 选型" demo with English brand names in speech

## Sibling skills

- `remotion-voiceover-chattts` — when you want fast/free Chinese-only and don't need cloning or English
- `remotion-voiceover-voxcpm` — when you want cloud-based cloning with much lighter setup

## Files in this skill

```
remotion-voiceover-indextts/
├── SKILL.md
├── scripts/
│   ├── tts_indextts.py
│   └── generate_voiceover.py
└── references/
    ├── indextts-setup.md
    ├── scene-format.md
    ├── script-to-scenes.md
    ├── emotion-control.md
    ├── remotion-integration.md
    └── templates/
        ├── scenes.example.json
        └── voiceover-root.example.tsx
```
