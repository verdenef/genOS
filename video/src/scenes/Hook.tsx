import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, pop, typed, useT} from '../anim';
import {theme} from '../theme';

const SLAM = ['Every.', 'Single.', 'Session.'];

export const Hook: FC = () => {
  const {t, fps} = useT();
  const glitching = t > 3.0 && t < 3.8;
  const jitter = glitching ? Math.sin(t * 90) * 14 : 0;
  const reply = ease(t, 1.6, 0.3) * (1 - ease(t, 3.6, 0.25));
  return (
    <AbsoluteFill style={{fontFamily: theme.sans}}>
      <div
        style={{
          position: 'absolute',
          right: 260,
          top: 170,
          padding: '22px 34px',
          borderRadius: 28,
          background: theme.blue,
          color: '#ffffff',
          fontSize: 46,
          fontWeight: 600,
          opacity: ease(t, 0.2, 0.2),
        }}
      >
        {typed('Where were we?', t, 0.3, 18)}
      </div>
      <div
        style={{
          position: 'absolute',
          left: 260,
          top: 330,
          maxWidth: 1000,
          padding: '22px 34px',
          borderRadius: 28,
          background: theme.panel,
          border: `2px solid ${theme.panelBorder}`,
          color: theme.text,
          fontSize: 42,
          opacity: reply,
          transform: `translateX(${jitter}px)`,
          textShadow: glitching ? `4px 0 ${theme.red}, -4px 0 ${theme.blueSoft}` : 'none',
        }}
      >
        I don't have context from previous sessions.
      </div>
      <div style={{position: 'absolute', top: 560, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 48}}>
        {SLAM.map((word, i) => {
          const s = pop(t, 4.0 + i * 0.6, fps);
          return (
            <div
              key={word}
              style={{
                fontSize: 130,
                fontWeight: 800,
                color: i === SLAM.length - 1 ? theme.blueSoft : theme.text,
                opacity: Math.min(1, s * 1.5),
                transform: `scale(${interpolate(s, [0, 1], [1.8, 1])})`,
              }}
            >
              {word}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
