---
name: remotion-integration
description: Wire VoxCPM .mp3 files into a Remotion composition via calculateMetadata + <Audio>
tags: remotion, calculateMetadata, audio, sequence, voxcpm
---

# Remotion integration (VoxCPM)

After `generate_voiceover.py` has written `public/voiceover/<comp-id>/<scene-id>.mp3`, wire them into your composition. Pattern: read `scenes.json` + measure audio durations in `calculateMetadata`, pass per-scene durations to the component, render one `<Sequence>` per scene with `<Audio>` inside.

VoxCPM always produces `.mp3`. The Root.tsx pattern below assumes this — no extension switching needed.

Prereqs (from `remotion-best-practices`):

- `rules/calculate-metadata.md`
- `rules/get-audio-duration.md`
- `rules/audio.md`

## Project deps

```bash
pnpm add @gradio/client tsx mediabunny
```

`@gradio/client` is what `tts_voxcpm.mts` imports at runtime. `tsx` runs the `.mts` file. `mediabunny` is for `getAudioDuration` in `calculateMetadata`.

## Root.tsx pattern

```tsx
import { Composition, CalculateMetadataFunction, staticFile } from 'remotion'
import { ALL_FORMATS, Input, UrlSource } from 'mediabunny'
import scenes from '../scenes.json'
import { Main, MainProps } from './Main'

const FPS = 30
const COMP_ID = 'Main'

async function getAudioDuration(src: string): Promise<number> {
  const input = new Input({
    formats: ALL_FORMATS,
    source: new UrlSource(src, { getRetryDelay: () => null }),
  })
  return input.computeDuration()
}

const calculateMetadata: CalculateMetadataFunction<MainProps> = async ({ props }) => {
  const sceneDurations = await Promise.all(
    scenes.map(async scene => {
      const src = staticFile(`voiceover/${COMP_ID}/${scene.id}.mp3`)
      const seconds = await getAudioDuration(src)
      return Math.ceil(seconds * FPS)
    }),
  )
  const totalFrames = sceneDurations.reduce((sum, d) => sum + d, 0)
  return {
    durationInFrames: totalFrames,
    props: { ...props, scenes, sceneDurations },
  }
}

export const RemotionRoot = () => (
  <Composition
    id={COMP_ID}
    component={Main}
    fps={FPS}
    width={1920}
    height={1080}
    defaultProps={{ scenes: [], sceneDurations: [] }}
    calculateMetadata={calculateMetadata}
  />
)
```

## Component pattern

```tsx
import { AbsoluteFill, Sequence, Audio, staticFile } from 'remotion'
import { Scene } from './Scene'

export type MainProps = {
  scenes: Array<{
    id: string
    text: string
    reference_audio?: string
    title?: string
    bullets?: string[]
  }>
  sceneDurations: number[]
}

export const Main: React.FC<MainProps> = ({ scenes, sceneDurations }) => {
  const COMP_ID = 'Main'
  let offset = 0
  return (
    <AbsoluteFill style={{ background: '#0a0a0a' }}>
      {scenes.map((scene, i) => {
        const from = offset
        const dur = sceneDurations[i]
        offset += dur
        const audioSrc = staticFile(`voiceover/${COMP_ID}/${scene.id}.mp3`)
        return (
          <Sequence key={scene.id} from={from} durationInFrames={dur} layout="none">
            <Scene title={scene.title} bullets={scene.bullets ?? []} />
            <Audio src={audioSrc} />
          </Sequence>
        )
      })}
    </AbsoluteFill>
  )
}
```

Key points:

- `<Audio>` inside `<Sequence>` so playback aligns with visual
- `layout="none"` because `<Sequence>` defaults to `<AbsoluteFill>`
- File extension is `.mp3` (VoxCPM output format)

## Reference audio convention

Store reference clips at `public/reference/`:

```
public/
├── reference/
│   └── host.wav         # speaker reference (used by all scenes)
└── voiceover/
    └── Main/
        ├── scene-01-...mp3
        └── ...
```

## Edge cases

### Network failures mid-batch

The public Space can fail any time. The orchestrator fails fast on the first error. To recover:

```bash
# Re-run with --skip-existing — only retries scenes that didn't produce output
python3 ~/.claude/skills/remotion-voiceover-voxcpm/scripts/generate_voiceover.py \
  scenes.json --composition-id Main --skip-existing
```

### Audio slightly longer than sequence

`Math.ceil(seconds * FPS)` rounds up so sequence ≥ audio. < 1 frame trailing silence is imperceptible.

### Transitions

Wrap in `<TransitionSeries>` from `@remotion/transitions`; subtract overlap from `totalFrames`. See `remotion-best-practices/rules/transitions.md`.

### Background music

Add `<Audio>` sibling outside per-scene sequences with low volume:

```tsx
<AbsoluteFill>
  <Audio src={staticFile('bgm.mp3')} volume={0.15} loop />
  {/* scenes */}
</AbsoluteFill>
```
