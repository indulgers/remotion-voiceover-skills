import React from 'react'
import {
  AbsoluteFill,
  Audio,
  Composition,
  Easing,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  CalculateMetadataFunction,
} from 'remotion'
import { ALL_FORMATS, Input, UrlSource } from 'mediabunny'

import scenes from '../scenes.json'

const FPS = 30
const WIDTH = 1920
const HEIGHT = 1080
const COMP_ID = 'TtsPick'

type Scene = {
  id: string
  text: string
  reference_audio: string
  emo_text?: string
  emo_audio?: string
  emo_alpha?: number
  title?: string
  bullets?: string[]
}

type MainProps = {
  scenes: Scene[]
  sceneDurations: number[]
}

async function getAudioDuration(src: string): Promise<number> {
  const input = new Input({
    formats: ALL_FORMATS,
    source: new UrlSource(src, { getRetryDelay: () => null }),
  })
  return input.computeDuration()
}

const calculateMetadata: CalculateMetadataFunction<MainProps> = async ({ props }) => {
  const sceneDurations = await Promise.all(
    (scenes as Scene[]).map(async scene => {
      const src = staticFile(`voiceover/${COMP_ID}/${scene.id}.wav`)
      const seconds = await getAudioDuration(src)
      return Math.ceil(seconds * FPS)
    }),
  )
  const totalFrames = sceneDurations.reduce((sum, d) => sum + d, 0)
  return {
    durationInFrames: totalFrames,
    props: { ...props, scenes: scenes as Scene[], sceneDurations },
  }
}

const SceneCard: React.FC<{ title?: string; bullets: string[] }> = ({ title, bullets }) => {
  const frame = useCurrentFrame()
  const { fps } = useVideoConfig()

  const titleOpacity = interpolate(frame, [0, 0.4 * fps], [0, 1], {
    extrapolateRight: 'clamp',
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  })
  const titleY = interpolate(frame, [0, 0.6 * fps], [40, 0], {
    extrapolateRight: 'clamp',
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  })

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(135deg, #0a0a14 0%, #16213e 100%)',
        color: '#f0f4ff',
        fontFamily: '-apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif',
        padding: 96,
        justifyContent: 'center',
        alignItems: 'flex-start',
      }}
    >
      {title ? (
        <div
          style={{
            fontSize: 120,
            fontWeight: 700,
            letterSpacing: '-0.02em',
            opacity: titleOpacity,
            transform: `translateY(${titleY}px)`,
            marginBottom: 48,
          }}
        >
          {title}
        </div>
      ) : null}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
        {bullets.map((b, i) => {
          const start = 0.4 * fps + i * 0.2 * fps
          const o = interpolate(frame, [start, start + 0.4 * fps], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          })
          const x = interpolate(frame, [start, start + 0.5 * fps], [-30, 0], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          })
          return (
            <div
              key={i}
              style={{
                fontSize: 56,
                fontWeight: 400,
                opacity: o,
                transform: `translateX(${x}px)`,
                color: '#a3b8ff',
              }}
            >
              · {b}
            </div>
          )
        })}
      </div>
    </AbsoluteFill>
  )
}

const Main: React.FC<MainProps> = ({ scenes, sceneDurations }) => {
  let offset = 0
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      {scenes.map((scene, i) => {
        const from = offset
        const dur = sceneDurations[i] ?? FPS * 5
        offset += dur
        const audioSrc = staticFile(`voiceover/${COMP_ID}/${scene.id}.wav`)
        return (
          <Sequence key={scene.id} from={from} durationInFrames={dur} layout="none">
            <SceneCard title={scene.title} bullets={scene.bullets ?? []} />
            <Audio src={audioSrc} />
          </Sequence>
        )
      })}
    </AbsoluteFill>
  )
}

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id={COMP_ID}
      component={Main}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
      defaultProps={{
        scenes: scenes as Scene[],
        sceneDurations: (scenes as Scene[]).map(() => FPS * 5),
      }}
      calculateMetadata={calculateMetadata}
    />
  )
}
