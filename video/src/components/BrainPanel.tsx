import type {FC} from 'react';
import {ease, pop, useT} from '../anim';
import {theme} from '../theme';

export const BRAIN_FILES = ['00_PROJECT.md', '20_PROGRESS.yaml', '30_DECISIONS.md', '50_ROADMAP.md'] as const;

export type Glow = {file: number; from: number; to: number; mode: 'read' | 'write'};

const ROW_TOP = 90;
const ROW_STEP = 84;
const ROW_HEIGHT = 68;

/** Left-edge center of row `i` for a panel placed at (x, y): where beams attach. */
export const brainRow = (i: number, x: number, y: number) => ({x, y: y + ROW_TOP + i * ROW_STEP + ROW_HEIGHT / 2});

/** The brain/ folder: four file rows that glow when read (soft teal) or written (solid teal). */
export const BrainPanel: FC<{x: number; y: number; w: number; glows?: Glow[]; appearAt?: number}> = ({x, y, w, glows = [], appearAt}) => {
  const {t, fps} = useT();
  const headEnter = appearAt === undefined ? 1 : Math.min(1, pop(t, appearAt, fps));
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w}}>
      <div style={{height: ROW_TOP, fontFamily: theme.sans, fontSize: 40, fontWeight: 800, color: theme.crimsonSoft, opacity: headEnter, transform: `translateY(${(1 - headEnter) * 40}px)`}}>brain/</div>
      {BRAIN_FILES.map((name, i) => {
        const glow = glows.find((g) => g.file === i && t >= g.from && t <= g.to + 0.4);
        const level = glow ? Math.min(ease(t, glow.from, 0.15), 1 - ease(t, glow.to, 0.4)) : 0;
        const write = glow?.mode === 'write';
        const enter = appearAt === undefined ? 1 : Math.min(1, pop(t, appearAt + i * 0.25, fps));
        return (
          <div
            key={name}
            style={{
              position: 'absolute',
              top: ROW_TOP + i * ROW_STEP,
              width: w,
              height: ROW_HEIGHT,
              display: 'flex',
              alignItems: 'center',
              padding: '0 24px',
              borderRadius: 12,
              fontFamily: theme.mono,
              fontSize: 28,
              color: level > 0.5 ? theme.text : theme.muted,
              border: `2px solid ${level > 0 ? (write ? theme.crimson : theme.crimsonSoft) : theme.panelBorder}`,
              background:
                level > 0
                  ? write
                    ? `rgba(239,35,60,${0.3 * level})`
                    : `rgba(255,59,92,${0.14 * level})`
                  : theme.panel,
              boxShadow: `inset 0 1px 0 rgba(255,255,255,0.04), 0 0 ${30 * level}px rgba(239,35,60,${0.5 * level})`,
              opacity: enter,
              transform: `translateY(${(1 - enter) * 40}px)`,
            }}
          >
            {name}
          </div>
        );
      })}
    </div>
  );
};
