import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, snap, useT} from '../anim';
import {Beam} from '../components/Beam';
import {BrainPanel} from '../components/BrainPanel';
import {HudGlyph} from '../components/HudGlyph';
import {Stamp} from '../components/Stamp';
import {Terminal} from '../components/Terminal';
import {theme} from '../theme';

export const Shield: FC = () => {
  const {t} = useT();
  const shieldActive = t >= 1.2;
  const pulse = shieldActive ? 0.5 + 0.5 * Math.sin((t - 1.2) * 3.2) : 0;
  const shieldIn = snap(t, 1.2, 0.35);
  const shieldFade = ease(t, 0.2, 0.3);

  const rippleP = ease(t, 1.62, 0.65);
  const showRipple = t >= 1.62 && rippleP < 1;

  return (
    <AbsoluteFill>
      <Terminal
        title="genos-cli"
        glyph="cli"
        x={110}
        y={130}
        w={960}
        h={470}
        lines={[
          {at: 0.4, text: 'uvx genos-cli@latest update', kind: 'cmd'},
          {at: 1.6, text: 'Kernel drift: v4.1 → v4.2.1 (dry-run plan)', kind: 'out'},
          {at: 3.8, text: 'pre-commit hook + doctor --fix: 0 errors', kind: 'ok'},
          {at: 5.0, text: 'Shielded: brain/, .obsidian/, custom agents', kind: 'ok'},
        ]}
      />
      <Stamp text="Kernel Updated · Brain Intact ✓" at={6.8} x={110} y={626} w={960} />
      <Beam from={{x: 1070, y: 360}} to={{x: 1192, y: 360}} at={1.2} dur={0.6} color={theme.crimsonSoft} />
      {showRipple ? (
        <svg
          width="1920"
          height="1080"
          viewBox="0 0 1920 1080"
          style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}
        >
          <circle
            cx={1196}
            cy={360}
            r={6 + 48 * rippleP}
            fill="none"
            stroke={theme.crimsonSoft}
            strokeWidth={2.5}
            opacity={(1 - rippleP) * 0.75}
          />
          <circle
            cx={1196}
            cy={360}
            r={4 + 32 * rippleP}
            fill="none"
            stroke={theme.rose}
            strokeWidth={1.5}
            opacity={(1 - rippleP) * 0.55}
          />
        </svg>
      ) : null}
      <div
        style={{
          position: 'absolute',
          left: 1196,
          top: 130,
          width: 614,
          height: 580,
          borderRadius: 22,
          border: `2px solid ${theme.crimson}`,
          background: 'rgba(239, 35, 60, 0.04)',
          boxShadow: `0 0 ${24 + 22 * pulse}px rgba(239, 35, 60, ${0.2 + 0.22 * pulse}), inset 0 0 28px rgba(239, 35, 60, ${0.06 + 0.08 * pulse})`,
          opacity: shieldFade,
        }}
      >
        <div
          style={{
            position: 'absolute',
            left: 22,
            top: 18,
            display: 'flex',
            alignItems: 'center',
            gap: 8,
            padding: '6px 14px',
            borderRadius: 999,
            background: 'rgba(239, 35, 60, 0.16)',
            border: `1.5px solid ${theme.crimsonSoft}`,
            fontFamily: theme.mono,
            fontSize: 16,
            fontWeight: 700,
            letterSpacing: '0.06em',
            color: theme.rose,
            opacity: 0.65 + 0.35 * shieldIn,
          }}
        >
          <HudGlyph kind="shield" size={16} color={theme.crimsonSoft} />
          <span>STRICT BRAIN SHIELD · 0 FILES TOUCHED</span>
        </div>
      </div>
      <BrainPanel x={1218} y={205} w={570} />
    </AbsoluteFill>
  );
};
