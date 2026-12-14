import type {FC} from 'react';
import {AbsoluteFill, Html5Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import {typedBlips} from './blips';
import {DialogueBox} from './components/DialogueBox';
import {HudRail} from './components/HudRail';
import {SceneShell} from './components/SceneShell';
import {sceneSchedule} from './dialogue';
import {CUE_VOLUME, musicVolume} from './mix';
import {SCENE_COMPONENTS} from './scenes';
import {BLIP, DIALOGUE, SCENES} from './script';
import {theme} from './theme';
import {layoutScenes} from './timing';

export type MainProps = {hasMusic: boolean};

export const Main: FC<MainProps> = ({hasMusic}) => {
  const {fps, durationInFrames} = useVideoConfig();
  const slots = layoutScenes(SCENES, fps);

  return (
    <AbsoluteFill style={{background: theme.bg}}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'radial-gradient(ellipse 75% 55% at 50% 38%, rgba(239, 35, 60, 0.09) 0%, rgba(153, 27, 27, 0.03) 45%, transparent 72%)',
          pointerEvents: 'none',
        }}
      />
      <HudRail />
      {SCENES.map((scene, i) => {
        const slot = slots[i];
        const Scene = SCENE_COMPONENTS[scene.id];
        const schedule = sceneSchedule(scene);
        const blips = typedBlips(schedule, scene.sfx);
        return (
          <Sequence key={scene.id} name={scene.id} from={slot.from} durationInFrames={slot.durationInFrames}>
            <SceneShell>
              <Scene />
            </SceneShell>
            <DialogueBox
              schedule={schedule}
              startSeconds={scene.startSeconds ?? DIALOGUE.startSeconds}
              sceneSeconds={slot.durationInFrames / fps}
            />
            {scene.sfx.map((cue, j) => (
              <Sequence key={`cue-${j}`} name={`sfx ${cue.name}`} from={Math.round(cue.atSeconds * fps)}>
                <Html5Audio src={staticFile(`sfx/${cue.name}.wav`)} volume={CUE_VOLUME} />
              </Sequence>
            ))}
            {blips.map((blip, j) => (
              <Sequence key={`blip-${j}`} name={`blip ${blip.variant}`} from={Math.round(blip.atSeconds * fps)}>
                <Html5Audio src={staticFile(`sfx/blip-${blip.variant}.wav`)} volume={BLIP.volume} />
              </Sequence>
            ))}
          </Sequence>
        );
      })}
      {hasMusic ? (
        <Html5Audio
          src={staticFile('music.mp3')}
          loop
          loopVolumeCurveBehavior="extend"
          volume={(f) => musicVolume(f, durationInFrames)}
        />
      ) : null}
    </AbsoluteFill>
  );
};
