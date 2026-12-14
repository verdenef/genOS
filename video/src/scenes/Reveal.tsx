import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {BrainPanel} from '../components/BrainPanel';
import {Wordmark} from '../components/Wordmark';

export const Reveal: FC = () => (
  <AbsoluteFill>
    <Wordmark at={0.2} size={200} x={960} y={250} />
    <BrainPanel x={649} y={430} w={570} appearAt={2.0} />
  </AbsoluteFill>
);
