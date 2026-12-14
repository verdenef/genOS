import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, snap, useT} from '../anim';
import {Beam} from '../components/Beam';
import {BrainPanel, brainRow, type Glow} from '../components/BrainPanel';
import {HudGlyph} from '../components/HudGlyph';
import {Terminal} from '../components/Terminal';
import {theme} from '../theme';

const BRAIN = {x: 740, y: 155, w: 440};
const writeGlow: Glow = {file: 1, from: 5.2, to: 6.8, mode: 'write'};
const readGlows: Glow[] = [0, 1, 2, 3].map((file) => ({file, from: 8.0 + file * 0.35, to: 8.95 + file * 0.35, mode: 'read'}));

export const Handoff: FC = () => {
  const {t} = useT();
  const cardX = interpolate(t, [0, 0.4, 2.15, 2.5], [-700, 0, 0, 700], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cardOpacity = 1 - ease(t, 2.2, 0.28);

  const main = snap(t, 2.5, 0.42);
  const mainFade = ease(t, 2.5, 0.22);
  const leftDim = 1 - 0.22 * ease(t, 7.2, 0.35);

  const rightP = snap(t, 7.0, 0.42);
  const rightFade = ease(t, 7.0, 0.18);
  const rightFlash = ease(t, 7.0, 0.15) * (1 - ease(t, 7.6, 0.4));

  const doneP = snap(t, 11.4, 0.38);
  const doneFade = ease(t, 11.4, 0.16);

  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          top: 0,
          bottom: 200,
          alignItems: 'center',
          justifyContent: 'center',
          gap: 24,
          opacity: cardOpacity,
          transform: `translateX(${cardX}px)`,
        }}
      >
        <div
          style={{
            fontFamily: theme.mono,
            fontSize: 24,
            fontWeight: 700,
            letterSpacing: '0.14em',
            color: theme.crimsonSoft,
          }}
        >
          CROSS-AGENT HANDOFF
        </div>
        <div
          style={{
            fontFamily: theme.sans,
            fontSize: 96,
            fontWeight: 800,
            letterSpacing: '-0.03em',
            textAlign: 'center',
            lineHeight: 1.05,
            color: theme.text,
          }}
        >
          Different agent.{' '}
          <span style={{color: theme.crimsonSoft, textShadow: '0 0 36px rgba(239,35,60,0.45)'}}>Same brain.</span>
        </div>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 14,
            padding: '12px 28px',
            borderRadius: 999,
            background: theme.panelElevated,
            border: `1.5px solid ${theme.crimsonDark}`,
            boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.06)',
            fontFamily: theme.mono,
            fontSize: 26,
            color: theme.rose,
          }}
        >
          <HudGlyph kind="planner" size={20} color={theme.crimsonSoft} />
          <span>Claude Desktop · Opus  →  brain/  →</span>
          <HudGlyph kind="agent" size={20} color={theme.crimsonSoft} />
          <span>Antigravity</span>
        </div>
      </AbsoluteFill>

      <AbsoluteFill style={{opacity: mainFade, transform: `translateX(${(1 - main) * 120}px)`}}>
        <div style={{opacity: leftDim}}>
          <Terminal
            title="Claude Desktop · Opus"
            glyph="planner"
            x={70}
            y={130}
            w={610}
            h={500}
            lines={[
              {at: 2.9, text: 'kickoff', kind: 'cmd'},
              {at: 3.7, text: 'Planned M2 · Auth flow', kind: 'out'},
              {at: 4.5, text: 'docs/plans/m2-auth.md', kind: 'ok'},
              {at: 5.2, text: 'brain/ updated', kind: 'ok'},
            ]}
          />
          <div
            style={{
              position: 'absolute',
              left: 70,
              top: 654,
              width: 610,
              height: 56,
              boxSizing: 'border-box',
              borderRadius: 12,
              background: theme.panelElevated,
              border: `1.5px solid ${theme.panelBorder}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: theme.mono,
              fontSize: 20,
              fontWeight: 700,
              color: theme.muted,
            }}
          >
            1 · PLAN IN CLAUDE DESKTOP (OPUS)
          </div>
        </div>

        <BrainPanel x={BRAIN.x} y={BRAIN.y} w={BRAIN.w} glows={[writeGlow, ...readGlows]} />
        <Beam from={{x: 680, y: 380}} to={brainRow(1, BRAIN.x, BRAIN.y)} at={5.1} color={theme.crimson} />
        {readGlows.map((g) => (
          <Beam
            key={g.file}
            from={{x: BRAIN.x + BRAIN.w, y: brainRow(g.file, BRAIN.x, BRAIN.y).y}}
            to={{x: 1240, y: 380}}
            at={g.from}
            color={theme.crimsonSoft}
          />
        ))}
        <div
          style={{
            position: 'absolute',
            left: BRAIN.x,
            top: 654,
            width: BRAIN.w,
            height: 56,
            boxSizing: 'border-box',
            borderRadius: 12,
            background: 'rgba(239, 35, 60, 0.14)',
            border: `1.5px solid ${theme.crimsonSoft}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: theme.mono,
            fontSize: 20,
            fontWeight: 700,
            color: theme.rose,
            opacity: ease(t, 11.0, 0.3),
          }}
        >
          ZERO CHAT HISTORY NEEDED
        </div>

        <div style={{opacity: rightFade, transform: `translateX(${(1 - rightP) * 48}px)`}}>
          <Terminal
            title="Antigravity"
            glyph="agent"
            x={1240}
            y={130}
            w={610}
            h={500}
            highlight={rightFlash}
            lines={[
              {at: 7.4, text: 'kickoff execute plan', kind: 'cmd'},
              {at: 8.4, text: 'Reading brain/…', kind: 'out'},
              {at: 9.8, text: 'Loaded M2 plan + state', kind: 'out'},
              {at: 10.7, text: 'Executing Task 1.', kind: 'ok'},
            ]}
          />
          <div
            style={{
              position: 'absolute',
              left: 1240,
              top: 654,
              width: 610,
              height: 56,
              boxSizing: 'border-box',
              borderRadius: 12,
              background: 'linear-gradient(135deg, rgba(26, 28, 36, 0.96), rgba(12, 30, 26, 0.96))',
              border: `1.5px solid ${theme.green}`,
              boxShadow: '0 14px 36px rgba(0,0,0,0.45), 0 0 20px rgba(52,211,153,0.18)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: theme.mono,
              fontSize: 20,
              fontWeight: 700,
              color: theme.green,
              opacity: doneFade,
              transform: `translateY(${(1 - doneP) * 14}px)`,
            }}
          >
            2 · EXECUTE IN ANTIGRAVITY · RESUMED ✓
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
