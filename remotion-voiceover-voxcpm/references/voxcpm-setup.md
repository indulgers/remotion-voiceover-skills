---
name: voxcpm-setup
description: VoxCPM via @gradio/client — proxy, .mts ESM, direct Space URL, voice cloning reference audio
tags: voxcpm, gradio, huggingface, proxy, esm
---

# VoxCPM (cloud) setup

`scripts/tts_voxcpm.mts` calls the public HuggingFace Space `openbmb/VoxCPM-Demo` via `@gradio/client`. Use this provider when you need **voice cloning** from a reference audio file. For plain TTS without cloning, prefer `chattts` (local, no network).

## Install

`@gradio/client` is the only dependency. Two options:

```bash
# A. install once globally for ad-hoc use
npm install -g @gradio/client tsx

# B. install per-project (recommended for projects under version control)
cd my-remotion-project
pnpm add -D @gradio/client tsx
```

The script is `.mts` so it runs as ESM via `npx -y tsx` without any `package.json` changes — Node would otherwise treat `.ts` as CJS and reject top-level `await`.

## Network: HTTPS_PROXY is required

The `@gradio/client` connect flow makes one or more requests to `*.hf.space`. Even though that subdomain is sometimes reachable directly via curl on CN networks, the underlying Node `fetch` (undici) often gets reset without a proxy. Symptoms:

```
TypeError: fetch failed
  [cause]: Error: Client network socket disconnected before secure TLS connection was established
```

Workaround: set `HTTPS_PROXY` (the orchestrator does this automatically via `--proxy`, default `http://127.0.0.1:7890` which is Clash's standard port):

```bash
HTTPS_PROXY=http://127.0.0.1:7890 HTTP_PROXY=http://127.0.0.1:7890 \
  npx -y tsx tts_voxcpm.mts --text "..." --out out.mp3
```

If your proxy is on a different port (Mihomo / Surge / etc.), pass `--proxy` to `generate_voiceover.py`:

```bash
python3 generate_voiceover.py scenes.json --composition-id Main --proxy http://127.0.0.1:7897
```

## Why we pass the full Space URL

`Client.connect('openbmb/VoxCPM-Demo')` internally hits `https://huggingface.co/api/spaces/...` to resolve the Space's address, then connects to `<owner>-<name>.hf.space`. The first hop (`huggingface.co`) is often blocked / unstable; the second hop (`*.hf.space`) is usually fine.

Solution: pass the full URL directly to skip the metadata lookup:

```ts
const client = await Client.connect('https://openbmb-voxcpm-demo.hf.space')
```

This is what `tts_voxcpm.mts` does.

## Voice cloning via reference audio

VoxCPM clones the voice from `reference_wav_path_input`. Provide a `--reference path/to/sample.wav` (e.g. 10–30s of clean speech in the voice you want to clone).

In scenes.json:

```json
{
  "id": "scene-03-outro",
  "text": "今天就到这里，再见。",
  "provider": "voxcpm",
  "reference_audio": "public/reference/host-voice.wav"
}
```

Keep `reference_audio` paths relative to the project root (or absolute). The orchestrator passes the path through to the script verbatim.

**Without `--reference`** the script falls back to a public English sample from gradio's test fixtures (via jsdelivr mirror — reachable in CN). Useful for smoke tests; not what you want for real videos because the resulting voice will sound English-accented.

## Output format

VoxCPM returns MP3. The orchestrator names files `<scene-id>.mp3` for voxcpm scenes (vs `.wav` for chattts). `<Audio>` from `@remotion/media` handles both transparently.

## Latency / quota

| Operation | Time | Notes |
|---|---|---|
| First `Client.connect()` per process | 2–5s | Negotiates session |
| Per-scene `predict()` for ~10s of audio | 5–15s | Network-bound |
| Total for a 5-scene voxcpm-only video | 30–80s | Sequential; orchestrator doesn't parallelize |

The public HF Space has no SLA. If it's down or rate-limited, the orchestrator will fail fast on the affected scene. Consider mirroring the model on your own Space for production use.

## Common errors

| Symptom | Fix |
|---|---|
| `Top-level await is currently not supported with the "cjs" output format` | The file must be `.mts` (or you must run it under an ESM-mode project). `tts_voxcpm.mts` already is. |
| `Cannot find package '@gradio/client'` | `pnpm add @gradio/client` in the project, or run from a dir that has it in node_modules |
| `Client network socket disconnected before secure TLS connection` | Missing HTTPS_PROXY — see above |
| `Space metadata could not be loaded` | huggingface.co metadata API blocked — pass full `*.hf.space` URL (already done) |
| `UNABLE_TO_GET_ISSUER_CERT` | If you tried bun: bun's bundled root CAs are incomplete. Use Node + tsx instead |
