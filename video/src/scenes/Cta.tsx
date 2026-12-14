import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, pop, snap, useT} from '../anim';
import {HudGlyph, RepoBadge} from '../components/HudGlyph';
import {Terminal} from '../components/Terminal';
import {Wordmark} from '../components/Wordmark';
import {theme} from '../theme';

const INTEGRATIONS = [
  'obra/superpowers',
  'msitarzewski/agency-agents',
  'Graphify-Labs/graphify',
  'DietrichGebert/ponytail',
] as const;

export const Cta: FC = () => {
  const {t, fps} = useT();
  const copied = pop(t, 2.4, fps);
  const flash = ease(t, 2.4, 0.15) * (1 - ease(t, 2.7, 0.5));
  const stripP = snap(t, 4.5, 0.38);
  const stripFade = ease(t, 4.5, 0.18);

  return (
    <AbsoluteFill>
      <Terminal
        title="Terminal"
        glyph="cli"
        x={360}
        y={120}
        w={1200}
        h={250}
        highlight={flash}
        lines={[
          {at: 0.4, text: 'uvx genos-cli init --sidecar', kind: 'cmd'},
          {at: 1.5, text: 'or at repo root: uvx genos-cli init', kind: 'out'},
        ]}
      />
      <div
        style={{
          position: 'absolute',
          left: 1380,
          top: 94,
          padding: '8px 20px',
          borderRadius: 30,
          background: theme.crimson,
          color: '#ffffff',
          fontFamily: theme.sans,
          fontSize: 28,
          fontWeight: 600,
          opacity: Math.min(1, copied * 1.5) * (1 - ease(t, 4.4, 0.3)),
        }}
      >
        Copied
      </div>
      <Wordmark at={3.4} size={144} x={960} y={485} />
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: 598,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 12,
          fontFamily: theme.mono,
          fontSize: 38,
          color: theme.text,
          opacity: ease(t, 4.0, 0.4),
        }}
      >
        <HudGlyph kind="repo" size={30} color={theme.crimsonSoft} />
        <span>github.com/verdenef/genOS</span>
      </div>
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: 694,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 14,
          opacity: stripFade,
          transform: `translateY(${(1 - stripP) * 14}px)`,
        }}
      >
        <span style={{fontFamily: theme.mono, fontSize: 15, fontWeight: 700, letterSpacing: '0.14em', color: theme.muted}}>
          INTEGRATES
        </span>
        {INTEGRATIONS.map((repo) => (
          <RepoBadge key={repo} repo={repo} size="sm" />
        ))}
      </div>
    </AbsoluteFill>
  );
};
