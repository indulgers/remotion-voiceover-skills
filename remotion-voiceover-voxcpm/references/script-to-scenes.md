---
name: script-to-scenes
description: Splitting a 口播稿 into scenes for VoxCPM — multilingual rules, reference audio recommendation
tags: scenes, script, splitting, voxcpm, multilingual
---

# Splitting a script into scenes (VoxCPM)

Use this when the user hands you a script (Chinese, English, or mixed) and you need to produce `scenes.json`.

## Multilingual is fine

VoxCPM handles English brand names, code-mixed text, and pure English natively. Put `ChatTTS`, `VoxCPM`, `IndexTTS`, `API`, `GitHub`, etc. directly into spoken `text`. No scrubbing needed.

## "One beat, one scene" principle

Each scene = one **animation beat**. New title / list / visual focus = new scene.

For talking-head / explainer videos:

- **1 scene per major idea**
- **6–15 seconds of audio per scene** (≈ 30–80 chars CN, ~20–50 words EN)
- **3–8 scenes total** for a 30–90 second video

Don't go below ~3s (jittery). Don't go above ~20s (viewers tune out).

## Sentence rules

Hard breaks (new scene):

- `。` `！` `？` `.` `!` `?` at end of thought
- Section transitions: "首先 / 第一 / Firstly", "接下来 / Then", "最后 / Lastly"

Soft breaks (stay in scene):

- `，` `、` `；` `,` `;`
- Quoted phrases

## ID naming

`scene-NN-purpose`:

- `NN` — 2-digit zero-padded for sort order
- `purpose` — kebab-case semantic label

## Length budget

| Metric | Value |
|---|---|
| CN speech speed | ~5 字/秒 |
| EN speech speed | ~3 words/sec |
| Inference time | ~5–15s per scene (network-bound) |

VoxCPM is fast enough that scene length is mostly about pacing, not compute cost.

## Reference audio matters

**Strongly recommend supplying `reference_audio` for every scene.** Without it, VoxCPM uses a public English sample fixture — the output sounds English-accented and inconsistent with your branding.

Workflow:

1. Record or source 10–30s of clean speech in the voice you want
2. Save to `public/reference/host.wav`
3. Put `"reference_audio": "public/reference/host.wav"` in every scene

For testing without a reference, you can call the script with `--text "..." --out test.mp3` (no `--reference`) to hear what the fallback voice sounds like.

## Worked example

**Raw script** (paste from user):

> Today we'll talk about three Chinese TTS options. 第一个是 ChatTTS, 本地跑, 免费. The second is VoxCPM, cloud-based with voice cloning. And IndexTTS is the heaviest but highest quality.

**Step 1 — no scrubbing needed**, brand names and code-mixed text are fine.

**Step 2 — split**:

```json
[
  {
    "id": "scene-01-hook",
    "text": "Today we'll talk about three Chinese TTS options.",
    "reference_audio": "public/reference/host.wav",
    "title": "TTS Options",
    "bullets": ["3 open-source models"]
  },
  {
    "id": "scene-02-chattts",
    "text": "第一个是 ChatTTS，本地跑，免费。",
    "reference_audio": "public/reference/host.wav",
    "title": "ChatTTS",
    "bullets": ["Local", "Free"]
  },
  {
    "id": "scene-03-voxcpm",
    "text": "The second is VoxCPM, cloud-based with voice cloning.",
    "reference_audio": "public/reference/host.wav",
    "title": "VoxCPM",
    "bullets": ["Cloud", "Voice cloning"]
  },
  {
    "id": "scene-04-indextts",
    "text": "And IndexTTS is the heaviest but highest quality.",
    "reference_audio": "public/reference/host.wav",
    "title": "IndexTTS",
    "bullets": ["Heavy", "Top quality"]
  }
]
```

Mixed CN/EN throughout, single cloned voice via shared `reference_audio`.

## When to ask the user

If the script is **ambiguous** about scene boundaries, ask:

> "I'd split this into N scenes — does this look right? [show 3-line preview]"

Iteration is cheap (~30s per scene); a few rounds is fine.

## Anti-patterns

- ❌ Omitting `reference_audio` for real videos — English fallback sounds bad
- ❌ Different `reference_audio` per scene without intent — voice switches mid-video
- ❌ Generating ahead of `HTTPS_PROXY` — TLS resets, hard to debug
- ❌ Putting stage directions in `text` (e.g. `"[pause] Welcome"` → speaks "open square bracket pause")
- ❌ Markdown / emoji in `text` (some get read aloud)
