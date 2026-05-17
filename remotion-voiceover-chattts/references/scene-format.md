---
name: scene-format
description: scenes.json schema for ChatTTS — fields, seed strategy, worked examples
tags: scenes, json, schema, chattts
---

# scenes.json schema (ChatTTS)

`scenes.json` drives both audio generation and Remotion's `calculateMetadata`. A JSON array of scene objects in playback order:

```json
[ { /* scene 1 */ }, { /* scene 2 */ }, ... ]
```

## Fields

| Field | Type | Required | Default | Notes |
|---|---|---|---|---|
| `id` | string | yes | — | Stable identifier; convention: `scene-NN-purpose` (e.g. `scene-01-intro`). Used as the audio filename. Filesystem-safe. |
| `text` | string | yes | — | **Chinese only.** No English words/letters/brand names (see SKILL.md Iron Law). Punctuation matters — `。` gives natural pauses. ≤ 80 Chinese chars per scene. |
| `seed` | integer | no | `42` | Speaker embedding seed. **Use the same seed across all scenes of one video** to keep the voice consistent. Different seeds → different voices. |
| `title` | string | no | — | Display title (template uses it). English OK here — it's visual only. |
| `bullets` | string[] | no | `[]` | Bullet points to animate during the scene (template uses them). English OK here too. |

Unknown fields are ignored — add your own (`notes`, `background_color`, etc.) for downstream use.

## Output

```
<public-dir>/voiceover/<composition-id>/<scene.id>.wav   # 24kHz mono IEEE float
```

## Worked examples

### Pure Chinese, single voice

```json
[
  {
    "id": "scene-01-intro",
    "text": "今天我们来聊聊用 AI 工具做视频。",
    "seed": 2222,
    "title": "AI 视频工具",
    "bullets": []
  },
  {
    "id": "scene-02-tools",
    "text": "我推荐三个开源选项，各有所长。",
    "seed": 2222,
    "title": "三个开源选项",
    "bullets": ["ChatTTS", "VoxCPM", "IndexTTS"]
  }
]
```

Note the `bullets` use English brand names freely (visual only), but `text` says "三个开源选项" instead of naming them — because ChatTTS would garble the English.

### Multiple speakers (different seeds)

```json
[
  { "id": "scene-01-host",  "text": "听众朋友们，今天我们请到了一位嘉宾。", "seed": 2222, "title": "主持人" },
  { "id": "scene-02-guest", "text": "大家好，很高兴来到这里。",         "seed": 7,    "title": "嘉宾" },
  { "id": "scene-03-host",  "text": "请先介绍一下你自己。",             "seed": 2222, "title": "主持人" }
]
```

Two voices: host uses `seed=2222`, guest uses `seed=7`. The seed determines the speaker; different seeds produce different speakers.

## Picking a seed

Different seeds produce dramatically different voices — some clear, some robotic, some too high/low. Workflow:

1. Pick 3–5 candidate seeds (e.g. `42`, `2222`, `1024`, `7`, `233`)
2. Generate a short test sentence with each:
   ```bash
   for s in 42 2222 1024 7 233; do
     python3 ~/.claude/skills/remotion-voiceover-chattts/scripts/tts_chattts.py \
       --text "你好，这是种子 $s 的声音测试。" \
       --out /tmp/seed-$s.wav --seed $s
   done
   ```
3. Listen, pick one
4. Bake the chosen seed into every scene's `seed` field

## When to use one big scenes.json vs. multiple

Prefer **one** scenes.json per Remotion composition. If you have multiple compositions in one project (e.g. `Main` + `TitleCard`), use separate scene files (`scenes.main.json`, `scenes.title.json`) and pass `--composition-id` to the orchestrator each time.
