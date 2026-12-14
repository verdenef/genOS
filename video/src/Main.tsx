import type {FC} from 'react';
import {AbsoluteFill, Html5Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import {blipSchedule} from './blips';
import {sceneWords} from './captions';
import {Caption} from './components/Caption';
import {SceneShell} from './components/SceneShell';
import {musicVolume} from './mix';
import {SCENE_COMPONENTS} from './scenes';
import {BLIP, CAPTION_WINDOW, SCENES} from './script';
import {theme} from './theme';
import {layoutScenes} from './timing';

export type MainProps = {hasMusic: boolean};

export const Main: FC<MainProps> = ({hasMusic}) => {
  const {fps, durationInFrames} = useVideoConfig();
  const slots = layoutScenes(SCENES, fps);

  return (
    <AbsoluteFill style={{background: theme.bg}}>
      {SCENES.map((scene, i) => {
        const slot = slots[i];
        const Scene = SCENE_COMPONENTS[scene.id];
        const words = sceneWords(scene, CAPTION_WINDOW);
        const blips = blipSchedule(words, scene.sfx);
        return (
          <Sequence key={scene.id} name={scene.id} from={slot.from} durationInFrames={slot.durationInFrames}>
            <SceneShell>
              <Scene />
            </SceneShell>
            <Caption words={words} />
            {scene.sfx.map((cue, j) => (
              <Sequence key={`cue-${j}`} name={`sfx ${cue.name}`} from={Math.round(cue.atSeconds * fps)}>
                <Html5Audio src={staticFile(`sfx/${cue.name}.wav`)} volume={0.5} />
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
