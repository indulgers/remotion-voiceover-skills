---
name: emotion-control
description: IndexTTS-2 emotion control — emo_text vs emo_audio vs emo_alpha, when to use which, examples
tags: indextts, emotion, expression, voice
---

# Emotion control (IndexTTS-2)

IndexTTS-2 supports three independent ways to add emotional expression to the generated speech. They're orthogonal to the speaker timbre (`reference_audio`): you keep the voice but change how it feels.

## Three approaches

### 1. No emotion (default)

Don't set `emo_text` or `emo_audio`. The model speaks in the reference's natural tone. **Use this 80% of the time** — most scenes don't need emotional dial-twisting.

### 2. Text-guided (`emo_text`)

Provide a short emotion-describing string. IndexTTS internally derives emotion vectors from it.

```json
{
  "id": "scene-scared",
  "text": "快躲起来！是他要来了！",
  "reference_audio": "public/reference/host.wav",
  "emo_text": "你吓死我了！你是鬼吗？",
  "emo_alpha": 0.6
}
```

- `emo_text` is **separate** from `text` — `text` is what gets spoken, `emo_text` describes the emotion
- Use **short, vivid emotional phrases**: `"开心死了！"`, `"快哭出来了"`, `"气炸了"`, `"完全惊呆"`, `"You scared me!"`
- Pair with `emo_alpha: 0.6` for naturalism (default of 1.0 is too dramatic with text-guided)

**When**: you want emotional flavor but don't have actual emotional reference clips. Easy and flexible.

### 3. Audio-guided (`emo_audio`)

Provide a reference audio clip of someone speaking with the target emotion.

```json
{
  "id": "scene-sad",
  "text": "我们要谈一件遗憾的事情。",
  "reference_audio": "public/reference/host.wav",
  "emo_audio": "public/reference/emo-sad.wav",
  "emo_alpha": 0.9
}
```

- `emo_audio` is a **different** audio file from `reference_audio`
- `reference_audio` controls **voice/timbre**, `emo_audio` controls **emotional contour**
- `emo_alpha: 1.0` (default) is fine since the model already has a clean signal
- 5–15s of emotional speech ideal

**When**: you have actual reference clips of the emotion you want, or need strong emotional control beyond what text descriptions can convey.

## emo_text vs emo_audio decision tree

```
Need emotion in this scene?
├── No  → omit both fields (most scenes)
├── Yes
    ├── Have emotional reference clip? → emo_audio (alpha 0.8–1.0)
    └── No clip, just description?     → emo_text (alpha 0.4–0.6)
```

## emo_alpha guide

| Range | Effect | Best for |
|---|---|---|
| 0.0–0.3 | Very subtle, barely audible emotion | Mature/serious content; small emotional accent |
| **0.4–0.6** | **Naturalistic, recognizable emotion** | **Most explainer / talking-head content with `emo_text`** |
| 0.7–0.9 | Strong, dramatic | Storytelling, dramatic narration, with `emo_audio` |
| 1.0 (default) | Maximum, can sound exaggerated | Cartoons / theatrical content |

If a scene sounds **too dramatic / forced** → lower `emo_alpha`.
If it sounds **flat / no emotion** → raise `emo_alpha`.

## Mutual exclusivity

**Don't set both `emo_text` and `emo_audio` on the same scene.** The orchestrator pre-validates and errors out if both are set. Pick one approach per scene.

## Don't over-use

It's tempting to add emotion to every scene. Don't. A 5-scene video where every scene has different emotion sounds artificial. Real narration is mostly even-toned with **occasional emotional accents** on key moments.

Recommended pattern:
- Scenes 1, 2, 4: no emotion (neutral / narrative)
- Scene 3: `emo_text` (climax / aside / surprising fact)
- Scene 5: no emotion (close)

## Speaker consistency

Emotion fields **don't affect timbre**. The voice stays the same as long as `reference_audio` stays the same. So a scared scene 2 and a happy scene 4 are still recognizably the same speaker, just with different emotional inflection.

This is a key advantage over models that mix voice + emotion in one knob (e.g. picking a "sad voice preset" would also change pitch/timbre).

## Examples by use case

### Documentary narration
Mostly no emotion. One or two scenes with `emo_text: "感慨万千"` at `emo_alpha: 0.4` for poignant moments.

### Storytelling / fiction
Use `emo_audio` extensively with reference clips matching each emotional beat.

### Tech explainer (what our demo does)
~90% no emotion. Skip these fields entirely; the natural reference tone is right.

### Tutorial / how-to
No emotion. Even tone is what learners want.

### Comedy / lighthearted
`emo_text: "开心死了！"` with `emo_alpha: 0.5` on punchlines.

## Use `use_random` if you want stochasticity

The underlying CLI also supports `--use-random` for stochastic generation, but the skill orchestrator doesn't expose it because it reduces voice cloning fidelity. If you need it for one-off experiments, call `tts_indextts.py` directly:

```bash
uv run --project $INDEXTTS_REPO python ~/.claude/skills/remotion-voiceover-indextts/scripts/tts_indextts.py \
  --text "..." --out /tmp/test.wav --reference voice.wav --emo-text "开心" --emo-alpha 0.5
```

(The orchestrator skips `--use-random` by design.)
