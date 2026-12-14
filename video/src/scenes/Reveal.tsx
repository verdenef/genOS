import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, snap, useT} from '../anim';
import {BrainPanel} from '../components/BrainPanel';
import {Wordmark} from '../components/Wordmark';
import {theme} from '../theme';

const EXTRA_FILES = ['40_BACKLOG.md', '60_AGENTS.md', 'systems/*.md'] as const;

export const Reveal: FC = () => {
  const {t} = useT();
  return (
    <AbsoluteFill>
      <Wordmark at={0.2} size={190} x={960} y={195} />
      <BrainPanel x={675} y={330} w={570} appearAt={2.0} />
      <div style={{position: 'absolute', top: 760, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 20}}>
        {EXTRA_FILES.map((file, i) => {
          const at = 4.5 + i * 0.14;
          const p = snap(t, at, 0.38);
          const fade = ease(t, at, 0.16);
          return (
            <div
              key={file}
              style={{
                padding: '10px 24px',
                borderRadius: 999,
                border: `1.5px solid ${theme.crimsonDark}`,
                background: 'rgba(153, 27, 27, 0.2)',
                boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.05)',
                color: theme.rose,
                fontFamily: theme.mono,
                fontSize: 22,
                fontWeight: 700,
                opacity: fade,
                transform: `translateY(${(1 - p) * 18}px)`,
              }}
            >
              {file}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
