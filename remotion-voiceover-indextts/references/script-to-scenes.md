---
name: script-to-scenes
description: Splitting a 口播稿 into scenes for IndexTTS-2 — multilingual rules, longer scenes OK, emotion notes
tags: scenes, script, splitting, indextts, multilingual
---

# Splitting a script into scenes (IndexTTS-2)

Use this when the user hands you a script (Chinese, English, or mixed) and you need to produce `scenes.json`.

## Multilingual is a feature

**Unlike ChatTTS, IndexTTS-2 handles English brand names, acronyms, and code-mixed text natively.** Put `ChatTTS`, `VoxCPM`, `IndexTTS`, `API`, `GPU`, `GitHub`, `Hugging Face` directly into spoken `text`. The model pronounces them correctly.

This unlocks much more natural narration for tech / product / explainer content where brand names matter.

## "One beat, one scene" principle

Each scene = one **animation beat**. New title / list / visual focus = new scene.

For talking-head / explainer videos:

- **1 scene per major idea** (intro, point 1, point 2, ..., conclusion)
- **8–18 seconds of audio per scene** (≈ 40–100 chars CN, ~25–60 words EN). IndexTTS handles longer scenes fine.
- **3–8 scenes total** for a 30–90 second video

Don't go below ~3s (jittery). Above ~25s is OK for IndexTTS but viewers tune out without visual change.

## Sentence rules

Hard breaks (new scene):

- `。` `！` `？` `.` `!` `?` at end of thought
- Section transitions: "首先 / 第一 / Firstly", "接下来 / Then", "最后 / Lastly", "总结 / In summary"

Soft breaks (stay in scene):

- `，` `、` `；` `,` `;`
- Quoted phrases
- Parenthetical asides

## ID naming

`scene-NN-purpose`:

- `NN` — 2-digit zero-padded for sort order
- `purpose` — kebab-case semantic label

The semantic suffix makes diffs readable when you reorder.

## Length budget

| Metric | Value |
|---|---|
| CN speech speed | ~5 字/秒 |
| EN speech speed | ~3 words/sec |
| Inference time on Mac MPS | ~80–120s per scene regardless of length (dominated by GPT autoregressive) |
| Inference time on CUDA + DeepSpeed | ~10–20s per scene |

**Practical implication on Mac**: making scenes longer doesn't hurt much because the per-scene fixed cost dominates. 5 scenes of 15s audio takes about the same time as 10 scenes of 7.5s audio. Prefer fewer, longer scenes on slow hardware.

## When to add emotion

Don't add emotion fields unless the scene's emotional tone differs from the reference audio's tone. Default (no `emo_text` / `emo_audio`) preserves the reference's natural tone, which is usually what you want.

Use `emo_text` when:
- You want a scene to sound surprised / scared / sad / happy / angry
- The reference is neutral, you want variation
- You're OK with `emo_alpha` 0.4–0.6 (more naturalistic)

Use `emo_audio` when:
- You have actual reference clips of the target emotion
- You want stronger emotion control (`emo_alpha` 0.8–1.0 works)

See `references/emotion-control.md` for the full breakdown.

## Worked example

**Raw script** (paste from user):

> 今天我们聊聊 TTS 选型。第一个是 ChatTTS，本地跑，免费，中文好，但音色随机。第二个是 VoxCPM，云端，支持声音克隆，多语言。第三个是 IndexTTS，质量最好，但模型最重，吃资源。总结一下：随便玩用 ChatTTS，要克隆音色用 VoxCPM，追求极致质量上 IndexTTS。

**Step 1 — no scrubbing needed** (English brand names stay in spoken text).

**Step 2 — split into scenes**:

```json
[
  {
    "id": "scene-01-hook",
    "text": "想给视频加 AI 配音，但开源 TTS 模型这么多，到底该选哪个？今天用一分钟说清楚三个最常见的选项，各自适合什么场景。",
    "reference_audio": "public/reference/host.wav",
    "title": "TTS 选型指南",
    "bullets": ["三个开源模型，怎么挑"]
  },
  {
    "id": "scene-02-chattts",
    "text": "第一个叫 ChatTTS。本地跑，模型大概一个 G，下载完之后完全离线，免费，对中文支持很好。但缺点是音色随机，每次换种子声音就变，做长视频要固定种子才能保持一致。",
    "reference_audio": "public/reference/host.wav",
    "title": "ChatTTS",
    "bullets": ["本地运行", "完全免费", "中文质量好", "音色需固定种子"]
  },
  {
    "id": "scene-03-voxcpm",
    "text": "第二个叫 VoxCPM。云端调用，最大的优势是可以做声音克隆，给一段你想要的音色样本，它就能用那个声音去念你的稿子。多语言也支持得很好，缺点是要联网。",
    "reference_audio": "public/reference/host.wav",
    "title": "VoxCPM",
    "bullets": ["云端服务", "声音克隆", "多语言支持", "需要联网"]
  },
  {
    "id": "scene-04-indextts",
    "text": "第三个叫 IndexTTS。质量是最高的，但模型也最大，差不多五个 G 起步。本地跑对硬件要求高，十六 G 内存的笔记本会比较吃力，适合追求极致音质的场景。",
    "reference_audio": "public/reference/host.wav",
    "title": "IndexTTS",
    "bullets": ["质量最高", "模型 5G+", "硬件要求高", "追求极致用它"]
  },
  {
    "id": "scene-05-pick",
    "text": "所以总结一下：随便玩玩，选 ChatTTS；要克隆音色，用 VoxCPM；追求质量、又有好硬件，选 IndexTTS。三个工具各有定位，别想着只用一个搞定所有事。",
    "reference_audio": "public/reference/host.wav",
    "title": "怎么选",
    "bullets": ["简单玩 → ChatTTS", "要克隆 → VoxCPM", "极致质量 → IndexTTS"]
  }
]
```

5 scenes × ~60–80 chars each, all share `reference_audio` → one consistent voice across the whole video. Total ≈ 55–65 seconds of audio.

## When to ask the user

If the script is **ambiguous** about scene boundaries (long paragraph, no punctuation, mixed topics), ask:

> "I'd split this into N scenes — does this look right? [show 3-line preview]"

On Mac, regen iteration takes ~8 min for 5 scenes, so don't iterate too many times — get it right earlier.

## Anti-patterns

- ❌ Different `reference_audio` per scene without intent — voice will switch mid-video
- ❌ Both `emo_text` and `emo_audio` on one scene (orchestrator errors out)
- ❌ Emotion on every scene — sounds artificial; reserve for moments of actual change
- ❌ Scenes < 3s of audio — jittery; not worth the per-scene fixed cost
- ❌ Putting stage directions in `text` (e.g. `"[pause] Welcome"` → TTS speaks "open square bracket pause")
- ❌ Markdown / emoji in `text` (some get read aloud)
