import type {FC} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {SCENES, type SceneId} from '../script';
import {theme} from '../theme';
import {layoutScenes} from '../timing';
import {GenosIcon} from './GenosIcon';

const STAGE_LABELS: Record<SceneId, string> = {
  hook: 'CONTEXT LOSS',
  reveal: 'PROJECT BRAIN',
  digest: 'BROWNFIELD DIGEST',
  kickoff: 'BOOT & PLAN',
  stack: 'ENGINEERING STACK',
  build: 'TIERED SDD & QA',
  shutdown: 'SANITY GATE',
  handoff: 'CROSS-AGENT HANDOFF',
  shield: 'SHIELDED UPGRADE',
  anywhere: 'UNIVERSAL & PROFILES',
  cta: 'QUICKSTART',
};

/** Continuous top HUD laser progress rail and stage counter across all 11 scenes. */
export const HudRail: FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const slots = layoutScenes(SCENES, fps);
  const found = slots.findIndex((s) => frame >= s.from && frame < s.from + s.durationInFrames);
  const idx = found >= 0 ? found : slots.length - 1;
  const current = slots[idx];
  const pct = Math.min(100, ((frame + 1) / Math.max(1, durationInFrames)) * 100);

  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 20}}>
      <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 3, background: 'rgba(255,255,255,0.05)'}}>
        <div
          style={{
            height: '100%',
            width: `${pct.toFixed(3)}%`,
            background: `linear-gradient(90deg, ${theme.crimsonDark}, ${theme.crimson}, ${theme.crimsonSoft})`,
            boxShadow: '0 0 12px rgba(239,35,60,0.65)',
          }}
        />
      </div>
      <div
        style={{
          position: 'absolute',
          top: 18,
          left: 72,
          right: 72,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          fontFamily: theme.mono,
          fontSize: 14,
          color: theme.muted,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 10, opacity: idx === 0 ? 0 : 0.72, letterSpacing: '0.14em'}}>
          <GenosIcon width={22} />
          <span>genOS // OS LIFECYCLE</span>
        </div>
        <div style={{opacity: 0.78, letterSpacing: '0.12em'}}>
          <span style={{color: theme.crimsonSoft, fontWeight: 700}}>{String(idx + 1).padStart(2, '0')}</span>
          {` / ${slots.length} · ${STAGE_LABELS[current.id as SceneId]}`}
        </div>
      </div>
    </div>
  );
};
