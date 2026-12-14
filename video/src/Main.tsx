import type {FC} from 'react';
import {AbsoluteFill, Html5Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import manifestJson from '../public/voice/manifest.json';
import {fallbackWords} from './captions';
import {Caption} from './components/Caption';
import {SceneShell} from './components/SceneShell';
import {musicVolume} from './mix';
import {SCENE_COMPONENTS} from './scenes';
import {PADDING, SCENES, type SfxName} from './script';
import {theme} from './theme';
import {layoutScenes, type Manifest} from './timing';

const manifest = manifestJson as Manifest;

export type MainProps = {hasMusic: boolean; sfx: SfxName[]};

export const Main: FC<MainProps> = ({hasMusic, sfx}) => {
  const {fps, durationInFrames} = useVideoConfig();
  const slots = layoutScenes(SCENES, manifest, fps, PADDING);
  const lead = Math.round(PADDING.leadSeconds * fps);
  const voiceWindows = slots.flatMap((slot) => {
    const entry = manifest.scenes[slot.id];
    return entry ? [{start: slot.from + lead, end: slot.from + lead + Math.ceil(entry.durationSeconds * fps)}] : [];
  });

  return (
    <AbsoluteFill style={{background: theme.bg}}>
      {SCENES.map((scene, i) => {
        const slot = slots[i];
        const Scene = SCENE_COMPONENTS[scene.id];
        const entry = manifest.scenes[scene.id];
        const words = entry
          ? entry.words.map((w) => ({...w, start: w.start + PADDING.leadSeconds, end: w.end + PADDING.leadSeconds}))
          : fallbackWords(scene.narration, PADDING.leadSeconds, scene.targetSeconds - PADDING.leadSeconds - PADDING.tailSeconds);
        return (
          <Sequence key={scene.id} name={scene.id} from={slot.from} durationInFrames={slot.durationInFrames}>
            <SceneShell>
              <Scene />
            </SceneShell>
            <Caption words={words} />
            {entry ? (
              <Sequence from={lead}>
                <Html5Audio src={staticFile(entry.file)} />
              </Sequence>
            ) : null}
            {scene.sfx
              .filter((cue) => sfx.includes(cue.name))
              .map((cue, j) => (
                <Sequence key={j} from={Math.round(cue.atSeconds * fps)}>
                  <Html5Audio src={staticFile(`sfx/${cue.name}.mp3`)} volume={0.5} />
                </Sequence>
              ))}
          </Sequence>
        );
      })}
      {hasMusic ? <Html5Audio src={staticFile('music.mp3')} loop loopVolumeCurveBehavior="extend" volume={(f) => musicVolume(f, voiceWindows, durationInFrames)} /> : null}
    </AbsoluteFill>
  );
};
