---
name: scene-format
description: scenes.json schema for VoxCPM — fields, reference_audio behavior, worked examples
tags: scenes, json, schema, voxcpm, cloud
---

# scenes.json schema (VoxCPM)

A JSON array of scene objects in playback order.

## Fields

| Field | Type | Required | Default | Notes |
|---|---|---|---|---|
| `id` | string | yes | — | `scene-NN-purpose` convention. Used as the audio filename. Filesystem-safe. |
| `text` | string | yes | — | CN / EN / mixed all fine — VoxCPM is multilingual. ≤ ~100 chars per scene. Punctuation gives natural pauses. |
| `reference_audio` | string (path) | no | English fallback | Voice clone source. **Strongly recommended for real videos**: without it, VoxCPM uses a public English sample fixture and the resulting voice sounds English-accented (fine for smoke tests, bad otherwise). Use the **same path** for all scenes to keep the voice consistent. |
| `title` | string | no | — | Display title (template uses it). |
| `bullets` | string[] | no | `[]` | Bullets to animate (template uses them). |

Unknown fields are ignored — add your own (`notes`, `background_color`, etc.).

## Output

```
<public-dir>/voiceover/<composition-id>/<scene.id>.mp3
```

VoxCPM always returns MP3, regardless of input format.

## Worked examples

### Example 1: Mixed CN/EN, single cloned voice

```json
[
  {
    "id": "scene-01-intro",
    "text": "Welcome to today's video, 今天我们聊 VoxCPM。",
    "reference_audio": "public/reference/host.wav",
    "title": "VoxCPM 介绍"
  },
  {
    "id": "scene-02-clone",
    "text": "It supports voice cloning from a short reference, 也支持中文。",
    "reference_audio": "public/reference/host.wav",
    "title": "声音克隆"
  }
]
```

Same `reference_audio` across scenes → same voice. Mixed CN/EN in `text` is fine.

### Example 2: No reference (smoke test only)

```json
[
  {
    "id": "scene-01",
    "text": "This is a smoke test."
  }
]
```

The fallback English voice will speak this. **Don't ship this** — sounds English-accented and not consistent with any branding.

### Example 3: Multilingual narrator

```json
[
  { "id": "scene-01-en", "text": "Today we'll talk about Chinese TTS.",     "reference_audio": "public/reference/narrator.wav" },
  { "id": "scene-02-cn", "text": "我们要聊聊中文 TTS。",                   "reference_audio": "public/reference/narrator.wav" },
  { "id": "scene-03-mix", "text": "VoxCPM 是一个 multilingual 模型。",     "reference_audio": "public/reference/narrator.wav" }
]
```

Same voice, three different language modes — VoxCPM handles all three.

## Reference audio sourcing

Quality of `reference_audio` directly determines clone quality. Tips:

- **10–30 seconds** is the sweet spot.
- **Clean speech only** — no background music, no other voices.
- **One speaker** throughout.
- **WAV preferred**, mp3 OK.
- **Match the language**: clone Chinese voice with Chinese reference, English with English. Cross-language works but sounds slightly off-accent.

## When to use one big scenes.json vs. multiple

Prefer **one** scenes.json per Remotion composition. Multiple compositions → separate scene files (`scenes.main.json`, `scenes.title.json`), pass `--composition-id` to the orchestrator each time.

## Public Space caveat

Every scene generation hits the public HuggingFace Space `openbmb/VoxCPM-Demo`. There's no SLA — expect occasional failures, rate limiting, or even the Space disappearing entirely. For production:

1. Fork the Space and self-host (free HF account → "Duplicate this Space")
2. Edit `tts_voxcpm.mts` line `Client.connect('https://openbmb-voxcpm-demo.hf.space')` to point at your fork
3. Better: run VoxCPM locally with `vllm` or similar, expose your own Gradio endpoint

The skill ships pointing at the public Space because it's the lowest-friction default.
