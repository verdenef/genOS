import type {FC} from 'react';
import {ease, pop, useT} from '../anim';
import {theme} from '../theme';

/** A plan file card that slides in at `at`; task i is checked from `ticks[i]` seconds (use Infinity for never). */
export const PlanCard: FC<{x: number; y: number; w: number; tasks: string[]; at: number; ticks: number[]}> = ({x, y, w, tasks, at, ticks}) => {
  const {t, fps} = useT();
  const enter = ease(t, at, 0.5);
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width: w,
        padding: '26px 32px',
        background: theme.panelElevated,
        border: '1.5px solid #343848',
        borderRadius: 18,
        boxShadow: '0 32px 80px rgba(0,0,0,0.72), inset 0 1px 0 rgba(255,255,255,0.08)',
        opacity: enter,
        transform: `translateX(${(1 - enter) * 120}px)`,
      }}
    >
      <div style={{fontFamily: theme.mono, fontSize: 24, color: theme.muted, marginBottom: 18}}>docs/plans/m2-auth.md</div>
      {tasks.map((task, i) => {
        const checked = pop(t, ticks[i] ?? Infinity, fps);
        return (
          <div key={task} style={{display: 'flex', alignItems: 'center', gap: 18, height: 58, fontFamily: theme.sans, fontSize: 32, color: theme.text}}>
            <div
              style={{
                width: 34,
                height: 34,
                borderRadius: 8,
                border: `3px solid ${checked > 0 ? theme.green : theme.muted}`,
                background: checked > 0 ? theme.green : 'transparent',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: theme.bg,
                fontSize: 26,
                fontWeight: 800,
              }}
            >
              <span style={{transform: `scale(${checked})`}}>✓</span>
            </div>
            <span style={{color: checked > 0.5 ? theme.muted : theme.text}}>{task}</span>
          </div>
        );
      })}
    </div>
  );
};
