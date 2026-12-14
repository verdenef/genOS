import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {BrainPanel} from './components/BrainPanel';
import {Wordmark} from './components/Wordmark';
import {theme} from './theme';

/** 1280×720 YouTube/README thumbnail: wordmark, promise, and a glowing brain/. */
export const Thumbnail: FC = () => (
  <AbsoluteFill style={{background: theme.bg}}>
    <Wordmark at={-10} size={170} x={330} y={230} />
    <div
      style={{
        position: 'absolute',
        left: 80,
        top: 340,
        width: 600,
        fontFamily: theme.sans,
        fontSize: 58,
        fontWeight: 800,
        lineHeight: 1.15,
        color: theme.text,
      }}
    >
      Your AI never starts from <span style={{color: theme.crimsonSoft}}>zero</span> again.
    </div>
    <BrainPanel x={720} y={170} w={480} glows={[{file: 1, from: -10, to: 100, mode: 'write'}]} />
  </AbsoluteFill>
);
