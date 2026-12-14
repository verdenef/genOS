import {useId, type FC} from 'react';
import {ease, snap, useT} from '../anim';
import {GENOS_ICON_PATH, GENOS_ICON_VIEWBOX} from '../icon';
import {theme} from '../theme';

/** Signature G → E → N → O → S ANSI polyline rendered as a thin crimson-to-rose laser trace. */
export const GenosIcon: FC<{at?: number; width: number}> = ({at = -10, width}) => {
  const {t} = useT();
  const uid = useId().replace(/:/g, '');
  const gradId = `genos-grad-${uid}`;
  const glowId = `genos-glow-${uid}`;
  const height = Math.round(width * (184 / 256));

  if (t < at) {
    return <div style={{width, height, flexShrink: 0}} />;
  }

  const p = at < 0 ? 1 : snap(t, at, 0.52);
  const flash = at < 0 ? 0 : ease(t, at, 0.14) * (1 - ease(t, at + 0.28, 0.32));
  const haloOpacity = 0.22 + 0.36 * flash;

  return (
    <svg
      width={width}
      height={height}
      viewBox={GENOS_ICON_VIEWBOX}
      style={{display: 'block', flexShrink: 0, overflow: 'visible'}}
    >
      <defs>
        <linearGradient id={gradId} x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stopColor={theme.crimson} />
          <stop offset="60%" stopColor={theme.crimsonSoft} />
          <stop offset="100%" stopColor={theme.rose} />
        </linearGradient>
        <filter id={glowId} x="-25%" y="-25%" width="150%" height="150%">
          <feGaussianBlur stdDeviation="3.2" result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      <path
        d={GENOS_ICON_PATH}
        pathLength={1}
        fill="none"
        stroke={theme.crimson}
        strokeWidth={8}
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray="1"
        strokeDashoffset={1 - p}
        opacity={haloOpacity}
      />
      <path
        d={GENOS_ICON_PATH}
        pathLength={1}
        fill="none"
        stroke={`url(#${gradId})`}
        strokeWidth={3.2}
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray="1"
        strokeDashoffset={1 - p}
        filter={`url(#${glowId})`}
      />
    </svg>
  );
};
