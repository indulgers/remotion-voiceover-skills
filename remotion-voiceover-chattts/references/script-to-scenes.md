---
name: script-to-scenes
description: Splitting a 口播稿 into scenes for ChatTTS — Chinese-only rules, English brand substitution
tags: scenes, script, splitting, chinese, chattts
---

# Splitting a script into scenes (ChatTTS)

Use this when the user hands you a Chinese paragraph and you need to produce `scenes.json`.

## Iron Law (restated)

**ChatTTS cannot pronounce English.** Any English word in the `text` field will be skipped, garbled, or read letter-by-letter. Before splitting into scenes, scrub the script:

| English in raw script | Replace in spoken text with |
|---|---|
| `ChatTTS`, `VoxCPM`, `IndexTTS` | `"第一个" / "第二个" / "第三个"` or `"那个本地跑的" / "那个云端的"` |
| `API`, `GPU`, `AI` | spell-out in Chinese — `"接口"`, `"显卡"`, `"AI"` actually works (2 letters often OK, but test) — or just describe |
| `Python`, `Node` | `"Python 脚本"` → `"脚本"`; `"Node.js"` → `"那个 JavaScript 运行时"` |
| Numbers in English (`5GB`) | `"五个 G"` or `"五 G"` |
| Letters (`A 方案`) | `"甲方案"` or `"第一个方案"` |

If the user insists on hearing brand names, switch to `remotion-voiceover-indextts` (multilingual) instead.

## "One beat, one scene" principle

Each scene = one **animation beat**. New title / list / visual focus = new scene. Continuing the same thought with same visual = same scene.

For talking-head / explainer videos:

- **1 scene per major idea** (intro, point 1, point 2, ..., conclusion)
- **6–15 seconds of audio per scene** (≈ 30–80 Chinese characters)
- **3–8 scenes total** for a 30–90 second video

Don't go below ~3s per scene (jittery on screen). Don't go above ~20s (viewers tune out).

## Chinese sentence rules

Hard breaks (new scene):

- `。` `！` `？` at the end of a thought
- Section transitions: "首先 / 第一", "接下来 / 然后", "最后 / 总结一下"

Soft breaks (stay in scene):

- `，` `、` `；`
- Quoted phrases

## ID naming

`scene-NN-purpose`:

- `NN` — 2-digit zero-padded for sort order. Use 3 digits if you'll exceed 99 scenes.
- `purpose` — kebab-case semantic label (`intro`, `hook`, `chattts`, `pricing`, `outro`, `cta`).

The semantic suffix makes diffs readable when you reorder scenes.

## Length budget

ChatTTS ~5 字/秒 → 80 字audio ≈ 16 seconds. Stay under 100 字 per scene unless you really want a long talking head shot with no visual change.

## Worked example

**Raw script** (paste from user):

> 今天我们聊聊 TTS 选型。第一个是 ChatTTS，本地跑，免费，中文好，但音色随机。第二个是 VoxCPM，云端，支持声音克隆，多语言。第三个是 IndexTTS，质量最好，但模型最重，吃资源。总结一下：随便玩用 ChatTTS，要克隆音色用 VoxCPM，追求极致质量上 IndexTTS。

**Step 1 — Strip English from spoken parts** (keep for visual):

> 今天我们聊聊 TTS 选型。第一个是本地跑的那个，免费，中文好，但音色随机。第二个是云端那个，支持声音克隆，多语言。第三个质量最好，但模型最重，吃资源。总结一下：随便玩用第一个，要克隆音色用第二个，追求极致质量上第三个。

Note: `TTS` here is borderline — 3 capital letters in a row, ChatTTS will likely read each letter ("T-T-S") which is acceptable. Test on your seed.

**Step 2 — Split into scenes**:

```json
[
  {
    "id": "scene-01-hook",
    "text": "今天我们聊聊 TTS 选型。",
    "seed": 2222,
    "title": "TTS 选型指南",
    "bullets": ["三个开源模型，怎么挑"]
  },
  {
    "id": "scene-02-chattts",
    "text": "第一个是本地跑的那个，免费，中文好，但音色随机。",
    "seed": 2222,
    "title": "ChatTTS",
    "bullets": ["本地运行", "完全免费", "中文质量好", "音色随机"]
  },
  {
    "id": "scene-03-voxcpm",
    "text": "第二个是云端那个，支持声音克隆，多语言。",
    "seed": 2222,
    "title": "VoxCPM",
    "bullets": ["云端服务", "声音克隆", "多语言支持"]
  },
  {
    "id": "scene-04-indextts",
    "text": "第三个质量最好，但模型最重，吃资源。",
    "seed": 2222,
    "title": "IndexTTS",
    "bullets": ["质量最高", "模型最大", "资源占用高"]
  },
  {
    "id": "scene-05-pick",
    "text": "总结一下：随便玩用第一个，要克隆音色用第二个，追求极致质量上第三个。",
    "seed": 2222,
    "title": "怎么选",
    "bullets": ["简单玩 → ChatTTS", "要克隆 → VoxCPM", "极致质量 → IndexTTS"]
  }
]
```

5 scenes × 15–30 chars each, all same seed → consistent voice. Total ≈ 35s. Brand names live in `title` / `bullets` (visual only).

## When to ask the user

If the script is **ambiguous** about scene boundaries (long paragraph, no punctuation, mixed topics), ask:

> "I'd split this into N scenes — does this look right? [show 3-line preview]"

If they're picky about pacing, offer 2–3 splits and let them pick. Each iteration is cheap (~1 min for 5 scenes once models are cached).

## Anti-patterns

- ❌ English in `text` — re-read the Iron Law section
- ❌ One scene per sentence regardless of length (15 micro-scenes from one paragraph)
- ❌ Putting the whole script in a single scene (no pacing, no `calculateMetadata` benefit)
- ❌ Different `seed` per chattts scene without intent (voice jumps mid-video)
- ❌ Including stage directions in `text` (`"[pause]"` → TTS says "open square bracket pause")
- ❌ Markdown / emoji in `text` (some get read aloud as "asterisk asterisk")
