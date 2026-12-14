import type {FC} from 'react';
import {interpolate} from 'remotion';
import {ease, snap, useT} from '../anim';
import {theme} from '../theme';
import {GenosIcon} from './GenosIcon';

/** The "[GenosIcon] genOS" lockup, centered on (x, y), resolving crisply at `at`. */
export const Wordmark: FC<{at: number; size: number; x: number; y: number}> = ({at, size, x, y}) => {
  const {t} = useT();
  const p = snap(t, at, 0.45);
  const fade = ease(t, at, 0.2);
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: `translate(-50%, -50%) translateY(${(1 - p) * 20}px) scale(${interpolate(p, [0, 1], [0.95, 1])})`,
        filter: `blur(${((1 - p) * 8).toFixed(2)}px)`,
        opacity: fade,
        display: 'flex',
        alignItems: 'center',
        gap: Math.round(size * 0.14),
        fontFamily: theme.sans,
        fontSize: size,
        fontWeight: 800,
        letterSpacing: '-0.03em',
        lineHeight: 1,
        whiteSpace: 'nowrap',
      }}
    >
      <GenosIcon at={at} width={Math.round(size * 0.96)} />
      <div>
        <span style={{color: theme.text}}>gen</span>
        <span style={{color: theme.crimson, textShadow: '0 0 36px rgba(239,35,60,0.4)'}}>OS</span>
      </div>
    </div>
  );
};
