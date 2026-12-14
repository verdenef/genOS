import type {FC} from 'react';
import {interpolate} from 'remotion';
import {ease, snap, useT} from '../anim';
import {theme} from '../theme';

/** Sleek HUD verification card revealed via crisp scan-wipe at `at`. */
export const Stamp: FC<{text: string; at: number; x: number; y: number; w?: number}> = ({text, at, x, y, w = 570}) => {
  const {t} = useT();
  if (t < at) return null;
  const p = snap(t, at, 0.42);
  const fade = ease(t, at, 0.16);
  const sweep = ease(t, at + 0.08, 0.55);
  const label = text.replace(/\s*✓\s*$/, '');
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width: w,
        height: 84,
        padding: '0 26px',
        borderRadius: 14,
        overflow: 'hidden',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        background: 'linear-gradient(135deg, rgba(26, 28, 36, 0.96) 0%, rgba(12, 30, 26, 0.96) 100%)',
        border: `2px solid ${theme.green}`,
        boxShadow: '0 18px 48px rgba(0,0,0,0.5), 0 0 28px rgba(52,211,153,0.2)',
        opacity: fade,
        transform: `translateY(${(1 - p) * 16}px)`,
        clipPath: `inset(0 ${((1 - p) * 100).toFixed(2)}% 0 0 round 14px)`,
      }}
    >
      <div
        style={{
          pointerEvents: 'none',
          position: 'absolute',
          top: 0,
          bottom: 0,
          width: 140,
          left: `${interpolate(sweep, [0, 1], [-30, 120])}%`,
          background: 'linear-gradient(90deg, transparent, rgba(52, 211, 153, 0.22), transparent)',
          transform: 'skewX(-20deg)',
          opacity: sweep > 0 && sweep < 1 ? 1 - Math.abs(sweep * 2 - 1) : 0,
        }}
      />
      <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
        <div
          style={{
            width: 36,
            height: 36,
            borderRadius: 10,
            background: theme.green,
            color: theme.bg,
            fontFamily: theme.sans,
            fontSize: 22,
            fontWeight: 800,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 0 18px rgba(52,211,153,0.45)',
          }}
        >
          ✓
        </div>
        <span style={{fontFamily: theme.sans, fontSize: 32, fontWeight: 700, letterSpacing: '-0.02em', color: theme.text}}>
          {label}
        </span>
      </div>
      <div
        style={{
          fontFamily: theme.mono,
          fontSize: 20,
          fontWeight: 700,
          letterSpacing: '0.08em',
          padding: '6px 14px',
          borderRadius: 8,
          background: 'rgba(52,211,153,0.14)',
          border: '1px solid rgba(52,211,153,0.45)',
          color: theme.green,
        }}
      >
        PASS
      </div>
    </div>
  );
};
