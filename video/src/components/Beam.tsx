import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, useT} from '../anim';
import {theme} from '../theme';

type Point = {x: number; y: number};
const lerp = (a: Point, b: Point, p: number): Point => ({x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p});

/** A dot with a short trail travelling from `from` to `to` between `at` and `at + dur`. */
export const Beam: FC<{from: Point; to: Point; at: number; dur?: number; color?: string}> = ({from, to, at, dur = 0.5, color = theme.tealSoft}) => {
  const {t} = useT();
  const p = ease(t, at, dur);
  if (t < at || p >= 1) return null;
  const head = lerp(from, to, p);
  const tail = lerp(from, to, Math.max(0, p - 0.25));
  return (
    <AbsoluteFill>
      <svg width="100%" height="100%" viewBox="0 0 1920 1080">
        <line x1={tail.x} y1={tail.y} x2={head.x} y2={head.y} stroke={color} strokeWidth={5} strokeLinecap="round" opacity={0.6} />
        <circle cx={head.x} cy={head.y} r={9} fill={color} />
      </svg>
    </AbsoluteFill>
  );
};
