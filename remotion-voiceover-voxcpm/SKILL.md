---
name: remotion-voiceover-voxcpm
description: "Triggers: 'voxcpm remotion', 'voxcpm video', 'remotion 云端配音', 'remotion 多语言配音', 'remotion voice cloning 云端', 'gradio tts remotion', 'modelbest tts'. Use when adding VoxCPM (HuggingFace Space, cloud, voice cloning, multilingual) voiceover to a Remotion composition. No model download, no GPU needed; needs HTTPS_PROXY in CN. Demo / personal use only — public Space has no SLA, recommend self-hosting for production."
metadata:
  tags: remotion, voiceover, tts, voxcpm, video, audio, cloud, voice-cloning, multilingual, gradio
---

## Iron Law

VoxCPM via this skill calls the **public HuggingFace Space** `openbmb/VoxCPM-Demo`. There's no SLA — the Space can be down, rate-limited, or deprecated at any time. **This skill is for demo / personal projects.** For production, fork the Space, self-host it, and update `tts_voxcpm.mts` to point at your URL.

## When to use

Use when:
- You want **voice cloning** without local 5GB+ setup (vs IndexTTS)
- You want **multilingual** support (CN/EN/mixed) without local 1GB+ setup (vs ChatTTS)
- You have a working **HTTP/HTTPS proxy** (Clash on 7890 or similar)
- It's OK if it occasionally fails when the public Space is down

**Don't use for**:
- Pure Chinese, no cloning needed → `remotion-voiceover-chattts` (faster, no proxy)
- Top-tier quality / emotion control → `remotion-voiceover-indextts` (heavier but better)
- Production / commercial use with reliability requirements — self-host VoxCPM first

## Workflow checklist

1. ⚠️ **REQUIRED** Confirm Remotion project exists; if not: `npx create-video@latest --yes --blank --no-tailwind <name>`
2. ⚠️ **REQUIRED** First-time only in your project: `pnpm add @gradio/client tsx mediabunny`
3. ⚠️ **REQUIRED** Export `HTTPS_PROXY` (most CN networks need it for `*.hf.space`)
4. Recommended: place a reference audio at `public/reference/host.wav` (otherwise VoxCPM uses an English fallback voice, sounds English-accented)
5. Author `scenes.json` — see `references/script-to-scenes.md` (CN/EN both fine)
6. Generate audio: `python3 <skill>/scripts/generate_voiceover.py scenes.json --composition-id <id>`
7. Wire `calculateMetadata` in `src/Root.tsx` — see `references/remotion-integration.md`, or copy `references/templates/voiceover-root.example.tsx`
8. ⛔ **BLOCKING** Smoke test: `npx remotion still <id> --frame=30`
9. Render: `npx remotion render <id> --output=<file>.mp4`

## Scene config format

Minimum `scenes.json`:

```json
[
  {
    "id": "scene-01-intro",
    "text": "Hello everyone, welcome to my channel.",
    "reference_audio": "public/reference/host.wav"
  },
  {
    "id": "scene-02-mixed",
    "text": "今天我们聊聊 VoxCPM 这个开源 TTS 模型。",
    "reference_audio": "public/reference/host.wav"
  }
]
```

| Field | Type | Required | Default | Notes |
|---|---|---|---|---|
| `id` | string | yes | — | `scene-NN-purpose` convention |
| `text` | string | yes | — | CN / EN / mixed all fine. ≤ ~100 chars per scene. |
| `reference_audio` | string (path) | no (but **strongly** recommended) | English fallback | Voice clone source. Use same path across scenes for consistency. Without it, you get an English-accented voice from a public test fixture. |
| `title`, `bullets` | string / string[] | no | — | Visual (template uses them); audio gen ignores. |

See `references/scene-format.md` for full table + worked examples.

## Provider quick reference

| | Detail |
|---|---|
| Output | `.mp3` |
| First-run cost | 0 — no model download, runs on HF's infra |
| Per-scene cost | ~5–15s for ~10s of audio (network-bound) |
| Voice cloning | ✅ optional (set `reference_audio`); fallback is English |
| Emotion control | ❌ — use `remotion-voiceover-indextts` if you need it |
| English support | ✅ Multilingual |
| Needs network | **Yes always.** And needs `HTTPS_PROXY` on most CN networks because `*.hf.space` is often blocked / unstable. |
| Reliability | Public Space, no SLA |

## Quick start

```bash
npx create-video@latest --yes --blank --no-tailwind my-talk && cd my-talk
pnpm install
pnpm add @gradio/client tsx mediabunny

mkdir -p public/reference
cp /path/to/your/voice-sample.wav public/reference/host.wav

cp ~/.claude/skills/remotion-voiceover-voxcpm/references/templates/scenes.example.json scenes.json
cp ~/.claude/skills/remotion-voiceover-voxcpm/references/templates/voiceover-root.example.tsx src/Root.tsx

HTTPS_PROXY=http://127.0.0.1:7890 HTTP_PROXY=http://127.0.0.1:7890 \
  python3 ~/.claude/skills/remotion-voiceover-voxcpm/scripts/generate_voiceover.py scenes.json --composition-id TtsPick

npx remotion render TtsPick --output=out.mp4
```

## Anti-patterns

- ❌ Omitting `HTTPS_PROXY` on CN networks — `*.hf.space` will fail with TLS reset
- ❌ Skipping `reference_audio` for real videos — fallback is English-accented, not what you want
- ❌ Different `reference_audio` per scene without intent — voice will switch
- ❌ Generating audio inside React render — pre-generate to `public/`
- ❌ Using the public Space for production — rate limits + no SLA; self-host

## References

- `references/voxcpm-setup.md` — `@gradio/client`, HTTPS_PROXY, .mts ESM trick, Space URL fallback
- `references/scene-format.md` — full scene schema
- `references/script-to-scenes.md` — splitting rules (multilingual, fallback voice warning)
- `references/remotion-integration.md` — `calculateMetadata` wiring + `<Audio>` patterns
- `references/templates/` — runnable 5-scene "TTS 选型" demo

## Sibling skills

- `remotion-voiceover-chattts` — pure Chinese, no cloning, fastest, no network needed
- `remotion-voiceover-indextts` — top quality + emotion control, local 8GB setup

## Files in this skill

```
remotion-voiceover-voxcpm/
├── SKILL.md
├── scripts/
│   ├── tts_voxcpm.mts
│   └── generate_voiceover.py
└── references/
    ├── voxcpm-setup.md
    ├── scene-format.md
    ├── script-to-scenes.md
    ├── remotion-integration.md
    └── templates/
        ├── scenes.example.json
        └── voiceover-root.example.tsx
```
