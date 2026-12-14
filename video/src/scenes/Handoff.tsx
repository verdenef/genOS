import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, useT} from '../anim';
import {Beam} from '../components/Beam';
import {BrainPanel, brainRow, type Glow} from '../components/BrainPanel';
import {Terminal} from '../components/Terminal';
import {theme} from '../theme';

const BRAIN = {x: 1240, y: 160};
const reads: Glow[] = [0, 1, 2, 3].map((file) => ({file, from: 3.8 + file * 0.4, to: 4.6 + file * 0.4, mode: 'read'}));

export const Handoff: FC = () => {
  const {t} = useT();
  const cardX = interpolate(t, [0, 0.35, 1.5, 1.8], [-700, 0, 0, 700], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cardOpacity = 1 - ease(t, 1.55, 0.25);
  const main = ease(t, 1.8, 0.35);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: cardOpacity}}>
        <div style={{transform: `translateX(${cardX}px)`, fontFamily: theme.sans, fontSize: 150, fontWeight: 800, color: theme.text}}>
          Next day
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{opacity: main, transform: `translateX(${(1 - main) * 300}px)`}}>
        <Terminal
          title="Cursor"
          x={110}
          y={120}
          w={1000}
          h={640}
          lines={[
            {at: 2.6, text: 'kickoff', kind: 'cmd'},
            {at: 3.6, text: 'Reading brain/…', kind: 'out'},
            {at: 6.2, text: 'You were mid-work on M2, task 4.', kind: 'out'},
            {at: 7.0, text: 'Resuming.', kind: 'ok'},
          ]}
        />
        <BrainPanel x={BRAIN.x} y={BRAIN.y} w={570} glows={reads} />
        {reads.map((g) => (
          <Beam key={g.file} from={brainRow(g.file, BRAIN.x, BRAIN.y)} to={{x: 1110, y: 320}} at={g.from} />
        ))}
        <div
          style={{
            position: 'absolute',
            left: 1240,
            top: 620,
            padding: '12px 26px',
            borderRadius: 40,
            border: `2px solid ${theme.crimsonSoft}`,
            background: 'rgba(153, 27, 27, 0.22)',
            color: theme.rose,
            fontFamily: theme.sans,
            fontSize: 34,
            fontWeight: 600,
            opacity: ease(t, 8.2, 0.4),
          }}
        >
          zero chat history needed
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
