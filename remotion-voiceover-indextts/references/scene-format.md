---
name: scene-format
description: scenes.json schema for IndexTTS-2 — required reference_audio, emotion fields, worked examples
tags: scenes, json, schema, indextts, voice-cloning, emotion
---

# scenes.json schema (IndexTTS-2)

A JSON array of scene objects in playback order.

## Fields

| Field | Type | Required | Default | Notes |
|---|---|---|---|---|
| `id` | string | yes | — | `scene-NN-purpose` convention. Used as the audio filename. Filesystem-safe. |
| `text` | string | yes | — | CN / EN / mixed all fine — IndexTTS is multilingual. ≤ ~100 chars per scene. Punctuation gives natural pauses. |
| `reference_audio` | string (path) | **yes** | — | Speaker timbre source — IndexTTS is zero-shot, ALWAYS clones. Use **same path** for all scenes to keep the voice consistent. 10–30s clean speech ideal. |
| `emo_text` | string | no | — | Text-guided emotion: a short phrase like `"你吓死我了！"` → fear. Mutually exclusive with `emo_audio`. Best with `emo_alpha: 0.6`. |
| `emo_audio` | string (path) | no | — | Audio-guided emotion: a clip of e.g. sad speech → speaks sad. Mutually exclusive with `emo_text`. |
| `emo_alpha` | float 0–1 | no | 1.0 (audio) / 0.6 (text) | Emotion strength. Higher = more dramatic. |
| `title` | string | no | — | Display title (template uses it). |
| `bullets` | string[] | no | `[]` | Bullets to animate (template uses them). |

Unknown fields are ignored — add your own (`notes`, `background_color`, etc.).

## Output

```
<public-dir>/voiceover/<composition-id>/<scene.id>.wav   # 22kHz mono PCM 16-bit
```

## Validation

The orchestrator pre-checks:
- Every scene has `reference_audio`
- No scene has both `emo_text` and `emo_audio`

A bad scenes.json halts before any audio is generated.

## Worked examples

### Example 1: Single voice, multilingual, no emotion

```json
[
  {
    "id": "scene-01-intro",
    "text": "今天我们聊 IndexTTS 这个开源模型，它在 GitHub 上开源，叫做 index-tts。",
    "reference_audio": "public/reference/host.wav",
    "title": "IndexTTS 介绍",
    "bullets": []
  },
  {
    "id": "scene-02-quality",
    "text": "和 ChatTTS、VoxCPM 比起来，IndexTTS 在质量上明显更高一档，特别是中英混合的场景。",
    "reference_audio": "public/reference/host.wav",
    "title": "对比",
    "bullets": ["质量更高", "中英混合更好"]
  }
]
```

Brand names (`IndexTTS`, `ChatTTS`, `VoxCPM`, `GitHub`, `index-tts`) all appear in spoken `text` — IndexTTS handles them fine.

### Example 2: Text-guided emotion

```json
[
  {
    "id": "scene-01-calm",
    "text": "今天聊一个比较轻松的话题。",
    "reference_audio": "public/reference/host.wav"
  },
  {
    "id": "scene-02-scared",
    "text": "快躲起来！是他要来了！他要来抓我们了！",
    "reference_audio": "public/reference/host.wav",
    "emo_text": "你吓死我了！你是鬼吗？",
    "emo_alpha": 0.6
  },
  {
    "id": "scene-03-back-to-calm",
    "text": "好了，回到正题。",
    "reference_audio": "public/reference/host.wav"
  }
]
```

Scene 2 sounds scared while still cloning the host voice. `emo_alpha: 0.6` keeps it naturalistic (1.0 sounds overly dramatic).

### Example 3: Audio-guided emotion

```json
[
  {
    "id": "scene-01-sad",
    "text": "我们要谈一件遗憾的事情。",
    "reference_audio": "public/reference/host.wav",
    "emo_audio": "public/reference/emo-sad.wav",
    "emo_alpha": 0.9
  }
]
```

`emo_audio` is a separate audio clip whose emotion will be copied onto your text, while `reference_audio` still controls the voice. Useful when you have actual emotional reference clips.

## Reference audio sourcing

Quality of the reference audio directly determines clone quality. Tips:

- **10–30 seconds** is the sweet spot. Less may not give the model enough info; more is wasted.
- **Clean speech only** — no background music, no other voices.
- **One speaker** throughout the clip.
- **44.1kHz / 48kHz WAV** preferred; mp3 works but lossy.
- **Match the language you'll generate** — clone Chinese voice with Chinese reference, English with English. Cross-language clone works but sounds slightly off-accent.

If you don't have a reference, you can use:
- Your own voice recorded into Voice Memos (export as `.m4a`, convert to `.wav` with ffmpeg)
- A clip from a podcast (mind licensing)
- One of the generated outputs from another TTS skill as a starting point (e.g. `remotion-voiceover-chattts` output)

## When to use one big scenes.json vs. multiple

Prefer **one** scenes.json per Remotion composition. Multiple compositions → separate scene files (`scenes.main.json`, `scenes.title.json`), pass `--composition-id` to the orchestrator each time.
