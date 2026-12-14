import type {FC} from 'react';
import {interpolate} from 'remotion';
import {pop, useT} from '../anim';
import {theme} from '../theme';

/** A rubber-stamp badge that lands at `at` (scales down from 2.2× with a slight tilt). */
export const Stamp: FC<{text: string; at: number; x: number; y: number}> = ({text, at, x, y}) => {
  const {t, fps} = useT();
  const s = pop(t, at, fps);
  if (s <= 0) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        padding: '14px 34px',
        border: `6px solid ${theme.green}`,
        borderRadius: 16,
        color: theme.green,
        fontFamily: theme.sans,
        fontSize: 60,
        fontWeight: 800,
        opacity: Math.min(1, s * 2),
        transform: `scale(${interpolate(s, [0, 1], [2.2, 1])}) rotate(-8deg)`,
      }}
    >
      {text}
    </div>
  );
};
