import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, useT} from '../anim';
import {theme} from '../theme';

type Point = {x: number; y: number};

/** Smooth cubic-Bezier signal trace with a glowing fiber-optic data pulse from `from` to `to`. */
export const Beam: FC<{from: Point; to: Point; at: number; dur?: number; color?: string}> = ({from, to, at, dur = 0.5, color = theme.crimsonSoft}) => {
  const {t} = useT();
  if (t < at - 0.12 || t > at + dur + 0.25) return null;
  const p = ease(t, at, dur);
  const traceFade = ease(t, at - 0.12, 0.14) * (1 - ease(t, at + dur, 0.24));
  const cx = (from.x + to.x) / 2;
  const d = `M ${from.x} ${from.y} C ${cx} ${from.y}, ${cx} ${to.y}, ${to.x} ${to.y}`;
  const pulseLen = 0.32;
  const dashOffset = interpolate(p, [0, 1], [pulseLen, -1]);
  const pulseOpacity = p > 0 && p < 1 ? 1 : 0;

  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <svg width="100%" height="100%" viewBox="0 0 1920 1080">
        <path d={d} fill="none" stroke={color} strokeWidth={2} opacity={0.28 * traceFade} />
        <circle cx={from.x} cy={from.y} r={3.5} fill={color} opacity={0.55 * traceFade} />
        <circle cx={to.x} cy={to.y} r={3.5} fill={color} opacity={0.55 * traceFade} />
        <path
          d={d}
          pathLength={1}
          fill="none"
          stroke={color}
          strokeWidth={9}
          strokeLinecap="round"
          strokeDasharray={`${pulseLen} 2`}
          strokeDashoffset={dashOffset}
          opacity={0.25 * pulseOpacity}
        />
        <path
          d={d}
          pathLength={1}
          fill="none"
          stroke={color}
          strokeWidth={3}
          strokeLinecap="round"
          strokeDasharray={`${pulseLen} 2`}
          strokeDashoffset={dashOffset}
          opacity={0.95 * pulseOpacity}
        />
      </svg>
    </AbsoluteFill>
  );
};
