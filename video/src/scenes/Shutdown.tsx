import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {Beam} from '../components/Beam';
import {BrainPanel, brainRow} from '../components/BrainPanel';
import {Stamp} from '../components/Stamp';
import {Terminal} from '../components/Terminal';
import {theme} from '../theme';

const BRAIN = {x: 1240, y: 160};

export const Shutdown: FC = () => (
  <AbsoluteFill>
    <Terminal
      title="Claude Code"
      glyph="cli"
      x={110}
      y={120}
      w={1000}
      h={640}
      lines={[
        {at: 0.5, text: 'shutdown', kind: 'cmd'},
        {at: 1.4, text: 'Updating brain/20_PROGRESS.yaml', kind: 'out'},
        {at: 2.2, text: 'doctor.py brain --budget: 28.7 / 32 KiB ✓', kind: 'out'},
        {at: 3.3, text: 'session_summary: "M2: task 4 next"', kind: 'ok'},
      ]}
    />
    <BrainPanel x={BRAIN.x} y={BRAIN.y} w={570} glows={[{file: 1, from: 2.2, to: 4.5, mode: 'write'}]} />
    <Beam from={{x: 1110, y: 320}} to={brainRow(1, BRAIN.x, BRAIN.y)} at={1.8} color={theme.crimson} />
    <Stamp text="Sanity Gate ✓" at={5.0} x={BRAIN.x} y={606} w={570} />
  </AbsoluteFill>
);
