---
name: remotion-voiceover-chattts
description: "Triggers: 'chattts remotion', 'remotion 中文配音', '本地 tts 视频', 'chattts video', '免费中文配音视频', 'remotion 配音 chattts', '中文 ai 配音 remotion'. Use when adding ChatTTS (local, free, Chinese-only) voiceover to a Remotion composition. Fast iteration, no API cost, no network. NOT for English voiceover — ChatTTS skips/garbles English tokens; use remotion-voiceover-indextts or remotion-voiceover-voxcpm for CN/EN mix or English."
metadata:
  tags: remotion, voiceover, tts, chattts, video, audio, chinese, local
---

## Iron Law

ChatTTS is a Chinese-only model. NEVER put English brand names, acronyms, or letters in spoken `text` — they will be skipped, garbled, or spelled letter-by-letter ("C-H-A-T"). Put English only in `title` / `bullets` (visual) and use Chinese paraphrases in spoken text (`"ChatTTS"` → `"第一个，本地那个"`).

## When to use

Use when:
- You need **pure Chinese** voiceover, fast and free
- You want **local-only** TTS (no network calls, no API keys)
- You're iterating rapidly — ChatTTS gives ~0.5× realtime (5s audio in 3s on M-series)

**Don't use for**:
- Mixed Chinese/English speech → use `remotion-voiceover-indextts` (highest quality, voice cloning) or `remotion-voiceover-voxcpm` (cloud, lighter)
- Voice cloning from a reference → use `remotion-voiceover-indextts` or `remotion-voiceover-voxcpm`
- Emotion control → use `remotion-voiceover-indextts`

## Workflow checklist

1. ⚠️ **REQUIRED** Confirm Remotion project exists; if not: `npx create-video@latest --yes --blank --no-tailwind <name>`
2. ⚠️ **REQUIRED** First-time only: install ChatTTS deps — see `references/chattts-setup.md`
3. Author `scenes.json` — if starting from raw text, load `references/script-to-scenes.md` (Chinese-only rules)
4. Generate audio: `python3 <skill>/scripts/generate_voiceover.py scenes.json --composition-id <id>`
5. Wire `calculateMetadata` in `src/Root.tsx` — see `references/remotion-integration.md`, or copy `references/templates/voiceover-root.example.tsx`
6. ⛔ **BLOCKING** Smoke test: `npx remotion still <id> --frame=30` — verify no audio path errors
7. Render: `npx remotion render <id> --output=<file>.mp4`
8. Verify: `npx remotion ffprobe <file>.mp4` shows 1 video + 1 audio stream

## Scene config format

Minimum `scenes.json`:

```json
[
  { "id": "scene-01-intro", "text": "你好，欢迎来到今天的分享。", "seed": 2222 },
  { "id": "scene-02-main",  "text": "我们要聊的是 ……", "seed": 2222 }
]
```

| Field | Type | Required | Default | Notes |
|---|---|---|---|---|
| `id` | string | yes | — | `scene-NN-purpose` convention |
| `text` | string | yes | — | **Chinese only**. Max ~80 chars per scene. |
| `seed` | int | no | `42` | **Same seed across all scenes = same voice.** Try 42 / 2222 / 1024 to find one you like. |
| `title`, `bullets` | string / string[] | no | — | Visual (template uses them); audio gen ignores. English OK here. |

See `references/scene-format.md` for full table and worked examples.

## Provider quick reference

| | Detail |
|---|---|
| Output | `.wav` @ 24kHz mono |
| First-run cost | ~1GB model download to `./asset/` (per cwd) |
| Per-scene cost | ~3s inference for 5s audio (M-series) |
| Voice cloning | ❌ (use `seed` for consistency instead) |
| Emotion control | ❌ |
| English support | ❌ — see Iron Law |
| Needs network | Only first run (model download) |

## Quick start

```bash
npx create-video@latest --yes --blank --no-tailwind my-talk && cd my-talk
pnpm install
pnpm add mediabunny

cp ~/.claude/skills/remotion-voiceover-chattts/references/templates/scenes.example.json scenes.json
cp ~/.claude/skills/remotion-voiceover-chattts/references/templates/voiceover-root.example.tsx src/Root.tsx

python3 ~/.claude/skills/remotion-voiceover-chattts/scripts/generate_voiceover.py scenes.json --composition-id TtsPick
npx remotion render TtsPick --output=out.mp4
```

## Anti-patterns

- ❌ English in `text` — see Iron Law
- ❌ Different `seed` per scene without intent — voice will jump around
- ❌ Generating audio inside React component — pre-generate to `public/`
- ❌ Hard-coding scene durations — use `calculateMetadata` + measured audio
- ❌ Cluttering the repo's `asset/` dir — add `/asset/` to `.gitignore` (or symlink a global cache; see setup doc)

## References

- `references/chattts-setup.md` — install, torch ≥ 2.2, scipy backend, HF mirror, MPS fallback
- `references/scene-format.md` — full schema + examples
- `references/script-to-scenes.md` — Chinese-only splitting rules, brand name substitution
- `references/remotion-integration.md` — `calculateMetadata` wiring + `<Audio>` patterns
- `references/templates/` — runnable 5-scene "TTS 选型" demo (all-Chinese version)

## Sibling skills

- `remotion-voiceover-indextts` — when you need English in speech, voice cloning, or emotion control
- `remotion-voiceover-voxcpm` — when you want cloud-based lightweight cloning + multilingual

## Files in this skill

```
remotion-voiceover-chattts/
├── SKILL.md
├── scripts/
│   ├── tts_chattts.py
│   ├── generate_voiceover.py
│   └── requirements.txt
└── references/
    ├── chattts-setup.md
    ├── scene-format.md
    ├── script-to-scenes.md
    ├── remotion-integration.md
    └── templates/
        ├── scenes.example.json
        └── voiceover-root.example.tsx
```
