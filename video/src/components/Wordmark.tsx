import type {FC} from 'react';
import {interpolate} from 'remotion';
import {pop, useT} from '../anim';
import {theme} from '../theme';

/** The "genOS" wordmark, centered on (x, y), springing in at `at`. */
export const Wordmark: FC<{at: number; size: number; x: number; y: number}> = ({at, size, x, y}) => {
  const {t, fps} = useT();
  const s = pop(t, at, fps);
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: `translate(-50%, -50%) scale(${interpolate(s, [0, 1], [0.6, 1])})`,
        opacity: Math.min(1, s * 1.5),
        fontFamily: theme.sans,
        fontSize: size,
        fontWeight: 800,
        letterSpacing: '-0.03em',
        whiteSpace: 'nowrap',
      }}
    >
      <span style={{color: theme.text}}>gen</span>
      <span style={{color: theme.blue}}>OS</span>
    </div>
  );
};
