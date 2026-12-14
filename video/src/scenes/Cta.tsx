import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, pop, useT} from '../anim';
import {Terminal} from '../components/Terminal';
import {Wordmark} from '../components/Wordmark';
import {theme} from '../theme';

export const Cta: FC = () => {
  const {t, fps} = useT();
  const copied = pop(t, 2.4, fps);
  const flash = ease(t, 2.4, 0.15) * (1 - ease(t, 2.7, 0.5));
  return (
    <AbsoluteFill>
      <Terminal
        title="Terminal"
        x={360}
        y={150}
        w={1200}
        h={260}
        highlight={flash}
        lines={[
          {at: 0.4, text: 'uvx genos-cli init --sidecar', kind: 'cmd'},
          {at: 1.5, text: 'or at repo root: uvx genos-cli init', kind: 'out'},
        ]}
      />
      <div
        style={{
          position: 'absolute',
          left: 1380,
          top: 120,
          padding: '8px 20px',
          borderRadius: 30,
          background: theme.crimson,
          color: '#ffffff',
          fontFamily: theme.sans,
          fontSize: 28,
          fontWeight: 600,
          opacity: Math.min(1, copied * 1.5) * (1 - ease(t, 3.4, 0.3)),
        }}
      >
        Copied
      </div>
      <Wordmark at={3.4} size={150} x={960} y={560} />
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: 680,
          textAlign: 'center',
          fontFamily: theme.mono,
          fontSize: 40,
          color: theme.muted,
          opacity: ease(t, 4.0, 0.4),
        }}
      >
        github.com/verdenef/genOS
      </div>
    </AbsoluteFill>
  );
};
