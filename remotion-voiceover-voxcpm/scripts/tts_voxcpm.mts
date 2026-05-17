#!/usr/bin/env -S npx -y tsx
// Generate a single audio file with VoxCPM (HuggingFace Space, via @gradio/client).
//
// Usage: npx -y tsx tts_voxcpm.mts --text "..." --out path/to/out.mp3 [--reference path/to/ref.wav]
//
// .mts extension forces ESM so top-level await works without package.json fiddling.
// Requires HTTPS_PROXY env var if huggingface.co subdomain is blocked locally.

import { readFile, writeFile, mkdir } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { dirname } from 'node:path'
import { pathToFileURL } from 'node:url'

// Resolve @gradio/client from the user project's node_modules (cwd), not the
// script's own location. The script lives in the skill dir, but the dep is
// installed in the user's Remotion project. Node ESM normally resolves from the
// script's directory; createRequire(cwd) + dynamic import lets us escape that.
const cwdRequire = createRequire(pathToFileURL(process.cwd() + '/').href)
let Client: typeof import('@gradio/client').Client
try {
  const resolved = cwdRequire.resolve('@gradio/client')
  const mod = await import(pathToFileURL(resolved).href)
  Client = mod.Client
} catch (err) {
  console.error('error: @gradio/client not found in the current project.')
  console.error('       Install it in your Remotion project:')
  console.error('         pnpm add @gradio/client tsx')
  console.error('       (or npm install @gradio/client tsx)')
  console.error('Underlying error:', (err as Error).message)
  process.exit(1)
}

const args = process.argv.slice(2)

function getArg(flag: string): string | undefined {
  const i = args.indexOf(flag)
  return i >= 0 ? args[i + 1] : undefined
}

if (args.includes('--help') || args.includes('-h')) {
  console.log(`Usage: tts_voxcpm.mts --text "..." --out path/to/out.mp3 [--reference path/to/ref.wav]

  --text       Text to synthesize (required)
  --out        Output .mp3 path (required)
  --reference  Reference audio for voice cloning (optional;
               defaults to a public English sample if omitted)
  --cfg        CFG value, default 2
`)
  process.exit(0)
}

const text = getArg('--text')
const out = getArg('--out')
const refPath = getArg('--reference')
const cfgValue = Number(getArg('--cfg') ?? '2')

if (!text || !out) {
  console.error('error: --text and --out are required (use --help)')
  process.exit(1)
}

let exampleAudio: Blob
if (refPath) {
  const buf = await readFile(refPath)
  exampleAudio = new Blob([buf])
} else {
  // Fallback: a short English WAV from gradio's test fixtures via jsdelivr mirror
  // (reachable from CN; raw.githubusercontent.com is often blocked).
  const res = await fetch('https://cdn.jsdelivr.net/gh/gradio-app/gradio@main/test/test_files/audio_sample.wav')
  if (!res.ok) {
    console.error(`error: failed to fetch reference audio: ${res.status} ${res.statusText}`)
    process.exit(1)
  }
  exampleAudio = await res.blob()
}

// Pass the full Space URL directly so the client skips the huggingface.co metadata
// lookup (often blocked locally). Subdomain *.hf.space is usually reachable.
const client = await Client.connect('https://openbmb-voxcpm-demo.hf.space')

const result = await client.predict('/generate', {
  text_input: text,
  control_instruction: '',
  reference_wav_path_input: exampleAudio,
  use_prompt_text: false,
  prompt_text_input: '',
  cfg_value_input: cfgValue,
  do_normalize: false,
  denoise: false,
})

const data = result.data as Array<{ url: string; orig_name?: string }>
const [audio] = data
if (!audio?.url) {
  console.error('error: VoxCPM did not return an audio URL:', result.data)
  process.exit(1)
}

const audioRes = await fetch(audio.url)
if (!audioRes.ok) {
  console.error(`error: failed to download audio: ${audioRes.status} ${audioRes.statusText}`)
  process.exit(1)
}
const audioBuf = Buffer.from(await audioRes.arrayBuffer())

const outDir = dirname(out)
if (outDir) await mkdir(outDir, { recursive: true })
await writeFile(out, audioBuf)
console.log(`saved ${out} bytes=${audioBuf.byteLength}`)
