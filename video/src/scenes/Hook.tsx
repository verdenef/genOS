import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, snap, typed, useT} from '../anim';
import {HudGlyph} from '../components/HudGlyph';
import {theme} from '../theme';

const SLAM = ['Every.', 'Single.', 'Session.'];

export const Hook: FC = () => {
  const {t} = useT();
  const wiped = t >= 1.6;
  const wipeFlash = ease(t, 1.6, 0.1) * (1 - ease(t, 2.0, 0.4));
  const meterPct = wiped ? 0 : 68 * ease(t, 0.15, 0.55);
  const stripJitter = t >= 1.6 && t < 2.1 ? Math.sin(t * 28) * 9 : 0;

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
          left: 480,
          top: 76,
          width: 960,
          height: 56,
          padding: '0 24px',
          boxSizing: 'border-box',
          borderRadius: 14,
          background: theme.panel,
          border: `1.5px solid ${wiped ? theme.crimson : theme.panelBorder}`,
          boxShadow: `0 14px 36px rgba(0,0,0,0.45), 0 0 ${28 * wipeFlash}px rgba(239,35,60,${0.45 * wipeFlash})`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          opacity: ease(t, 0.1, 0.2),
          transform: `translateX(${stripJitter}px)`,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 12, fontFamily: theme.mono, fontSize: 19, color: theme.muted}}>
          <HudGlyph kind="cli" size={20} color={theme.crimsonSoft} />
          <span>SESSION #3 · NEW CHAT</span>
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
          <div
            style={{
              width: 140,
              height: 8,
              borderRadius: 999,
              background: 'rgba(255,255,255,0.06)',
              overflow: 'hidden',
              border: `1px solid ${wiped ? theme.crimsonDark : theme.panelBorder}`,
            }}
          >
            <div
              style={{
                width: `${meterPct}%`,
                height: '100%',
                background: theme.muted,
                borderRadius: 999,
              }}
            />
          </div>
          <span
            style={{
              fontFamily: theme.mono,
              fontSize: 18,
              fontWeight: wiped ? 700 : 400,
              color: wiped ? theme.crimsonSoft : theme.muted,
            }}
          >
            {wiped ? 'MEMORY: 0 KB · WIPED' : 'PRIOR CONTEXT: LOADING…'}
          </span>
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          right: 260,
          top: 172,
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
          top: 326,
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

      <div style={{position: 'absolute', top: 548, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 48}}>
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
                  textShadow: i === SLAM.length - 1 ? '0 0 42px rgba(239, 35, 60, 0.55)' : 'none',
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

      <div style={{position: 'absolute', top: 724, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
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
