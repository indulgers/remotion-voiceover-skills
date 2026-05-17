# remotion-voiceover-skills

Three [Claude Code](https://claude.com/claude-code) skills for generating videos with AI voiceover via [Remotion](https://www.remotion.dev/), each specialized for a different open-source TTS model.

## What's in here

| Skill | TTS model | Use when | Strength | Weakness |
|---|---|---|---|---|
| [`remotion-voiceover-chattts`](./remotion-voiceover-chattts) | [ChatTTS](https://github.com/2noise/ChatTTS) | Fast/free pure-Chinese demos | Local, ~RTF 0.5 on M-series, no network after first run | Chinese only — skips/garbles English |
| [`remotion-voiceover-indextts`](./remotion-voiceover-indextts) | [IndexTTS-2](https://github.com/index-tts/index-tts) | Top quality + voice cloning + emotion control | Highest quality, multilingual, zero-shot cloning, emotion API | Heavy setup (~8GB), ~RTF 5–30 on Apple Silicon (use CUDA for production) |
| [`remotion-voiceover-voxcpm`](./remotion-voiceover-voxcpm) | [VoxCPM](https://huggingface.co/openbmb/VoxCPM-0.5B) via HF Space | Cloud-based cloning, no local install | No model download, multilingual, voice cloning | Needs HTTPS_PROXY in CN, public Space has no SLA |

All three skills follow the same workflow:

1. Author `scenes.json` (list of scenes with text + optional metadata)
2. Run `scripts/generate_voiceover.py` to produce one audio file per scene under `public/voiceover/<comp-id>/`
3. Wire `calculateMetadata` in `src/Root.tsx` to measure audio durations dynamically
4. `npx remotion render` produces an MP4 with the voiceover baked in

## Installing

These are Claude Code skills, intended to live under `~/.claude/skills/`:

```bash
git clone https://github.com/indulgers/remotion-voiceover-skills.git ~/repos/remotion-voiceover-skills

# Symlink whichever skills you want active (Claude Code reads from ~/.claude/skills/)
ln -s ~/repos/remotion-voiceover-skills/remotion-voiceover-chattts  ~/.claude/skills/
ln -s ~/repos/remotion-voiceover-skills/remotion-voiceover-indextts ~/.claude/skills/
ln -s ~/repos/remotion-voiceover-skills/remotion-voiceover-voxcpm   ~/.claude/skills/
```

Each skill's `SKILL.md` explains its trigger keywords, workflow, and setup. Claude will load whichever one matches your prompt.

## Picking a skill

```
Need English in spoken audio?
├── No  → remotion-voiceover-chattts (fastest, simplest)
├── Yes
    ├── Want voice cloning + heavy setup OK?
    │   ├── Local + best quality + emotion control → remotion-voiceover-indextts
    │   └── Cloud + lighter setup                  → remotion-voiceover-voxcpm
    └── Just multilingual, no cloning needed       → remotion-voiceover-voxcpm
```

## Each skill is self-contained

Each top-level directory is a complete skill:

```
remotion-voiceover-<provider>/
├── SKILL.md                  # Trigger keywords, workflow, Iron Law
├── scripts/
│   ├── tts_<provider>.{py,mts}  # Single-scene synthesizer (CLI)
│   ├── generate_voiceover.py    # scenes.json → audio file batch
│   └── requirements.txt          # (chattts only)
└── references/
    ├── <provider>-setup.md   # Install + env + gotchas
    ├── scene-format.md       # scenes.json schema
    ├── script-to-scenes.md   # How to split a script into scenes
    ├── remotion-integration.md  # calculateMetadata + <Audio> wiring
    ├── emotion-control.md    # (indextts only)
    └── templates/
        ├── scenes.example.json
        └── voiceover-root.example.tsx
```

## Credits

- [ChatTTS](https://github.com/2noise/ChatTTS) by 2noise
- [IndexTTS](https://github.com/index-tts/index-tts) by bilibili (Wei Deng, Siyi Zhou, Jingchen Shu, Xun Zhou, Jinchao Wang, Yiquan Zhou, Yi He, Lu Wang)
- [VoxCPM](https://github.com/OpenBMB/VoxCPM) by ModelBest / OpenBMB
- [Remotion](https://www.remotion.dev/) for the rendering pipeline
- [Claude Code](https://claude.com/claude-code) for the skill harness

## License

MIT — see [LICENSE](./LICENSE).
