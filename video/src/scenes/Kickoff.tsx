import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {Beam} from '../components/Beam';
import {BrainPanel, brainRow, type Glow} from '../components/BrainPanel';
import {PlanCard} from '../components/PlanCard';
import {Terminal} from '../components/Terminal';

const BRAIN = {x: 1240, y: 160};
const TERMINAL_PORT = {x: 1110, y: 320};
export const PLAN_TASKS = ['Write failing auth test', 'Implement login', 'Refactor session store', 'Wire logout'];

const reads: Glow[] = [0, 1, 2, 3].map((file) => ({file, from: 1.8 + file * 0.5, to: 2.7 + file * 0.5, mode: 'read'}));

export const Kickoff: FC = () => (
  <AbsoluteFill>
    <Terminal
      title="Claude Code"
      glyph="cli"
      x={110}
      y={120}
      w={1000}
      h={640}
      lines={[
        {at: 0.5, text: 'kickoff', kind: 'cmd'},
        {at: 1.5, text: 'Reading brain/…', kind: 'out'},
        {at: 3.4, text: 'BOOT budget: 28.7 / 32 KiB ✓', kind: 'out'},
        {at: 4.3, text: 'Active milestone: M2 · Auth flow', kind: 'out'},
        {at: 5.1, text: 'Plan saved: docs/plans/m2-auth.md', kind: 'ok'},
      ]}
    />
    <BrainPanel x={BRAIN.x} y={BRAIN.y} w={570} glows={reads} />
    {reads.map((g) => (
      <Beam key={g.file} from={brainRow(g.file, BRAIN.x, BRAIN.y)} to={TERMINAL_PORT} at={g.from} />
    ))}
    <PlanCard x={560} y={470} w={600} tasks={PLAN_TASKS} at={6.0} ticks={[Infinity, Infinity, Infinity, Infinity]} />
  </AbsoluteFill>
);
