import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, snap, typed, useT} from '../anim';
import {theme} from '../theme';

const SLAM = ['Every.', 'Single.', 'Session.'];

export const Hook: FC = () => {
  const {t} = useT();
  const glitching = t > 3.0 && t < 3.8;
  const jitter = glitching ? Math.sin(t * 20) * 14 : 0;
  const reply = ease(t, 1.6, 0.3) * (1 - ease(t, 3.6, 0.25));
  const lineWidth = snap(t, 4.0, 1.55) * 960;
  const lineOpacity = ease(t, 4.0, 0.25) * 0.85;
  return (
    <AbsoluteFill style={{fontFamily: theme.sans}}>
      <div
        style={{
          position: 'absolute',
          right: 260,
          top: 170,
          padding: '22px 34px',
          borderRadius: 28,
          background: `linear-gradient(135deg, ${theme.crimsonDark}, ${theme.crimson})`,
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
          textShadow: glitching ? `4px 0 ${theme.crimson}, -4px 0 ${theme.rose}` : 'none',
        }}
      >
        I don't have context from previous sessions.
      </div>
      <div style={{position: 'absolute', top: 552, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 48}}>
        {SLAM.map((word, i) => {
          const at = 4.0 + i * 0.6;
          const p = snap(t, at, 0.38);
          const fade = ease(t, at, 0.14);
          return (
            <div key={word} style={{overflow: 'hidden', padding: '8px 8px 16px'}}>
              <div
                style={{
                  fontSize: 126,
                  fontWeight: 800,
                  letterSpacing: '-0.04em',
                  lineHeight: 1.05,
                  color: i === SLAM.length - 1 ? theme.crimsonSoft : theme.text,
                  textShadow: i === SLAM.length - 1 ? '0 0 42px rgba(220, 38, 38, 0.55)' : 'none',
                  opacity: fade,
                  transform: `translateY(${(1 - p) * 115}%)`,
                  filter: `blur(${((1 - p) * 10).toFixed(2)}px)`,
                }}
              >
                {word}
              </div>
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', top: 726, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <div
          style={{
            height: 2,
            width: lineWidth,
            opacity: lineOpacity,
            background: `linear-gradient(90deg, transparent, ${theme.crimson}, ${theme.crimsonSoft}, transparent)`,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
