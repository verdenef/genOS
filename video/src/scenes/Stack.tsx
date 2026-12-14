import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, snap, useT} from '../anim';
import {Beam} from '../components/Beam';
import {RepoBadge} from '../components/HudGlyph';
import {Window} from '../components/Window';
import {theme} from '../theme';

const GATES = [
  {
    at: 1.0,
    y: 140,
    title: '1 · Workforce Persona Gate',
    repo: 'msitarzewski/agency-agents',
    sub: '60_AGENTS.md · install_agent.py — domain rules read from disk, clean core',
  },
  {
    at: 3.6,
    y: 340,
    title: '2 · Graphify AST Topology',
    repo: 'Graphify-Labs/graphify',
    sub: '--code-only offline call graph — callers, callees & blast radius',
  },
  {
    at: 6.2,
    y: 540,
    title: '3 · Ponytail Restraint',
    repo: 'DietrichGebert/ponytail',
    sub: 'YAGNI → Reuse → Stdlib — prunes bloat before coding',
  },
] as const;

const TIERS = [
  {name: 'Flagship', role: 'Plan & Architecture', color: theme.crimson, bg: 'rgba(239, 35, 60, 0.14)'},
  {name: 'Balanced', role: 'SDD / Daily Build', color: theme.crimsonSoft, bg: 'rgba(255, 59, 92, 0.1)'},
  {name: 'Fast', role: 'Shutdown & Doctor', color: theme.green, bg: 'rgba(52, 211, 153, 0.1)'},
] as const;

const BEAM_TARGETS = [308, 400, 492] as const;
const BEAM_TIMES = [8.4, 8.65, 8.9] as const;

export const Stack: FC = () => {
  const {t} = useT();
  const rightP = snap(t, 8.4, 0.42);
  const rightFade = ease(t, 8.4, 0.18);
  const chipP = snap(t, 9.4, 0.38);
  const chipFade = ease(t, 9.4, 0.16);

  return (
    <AbsoluteFill>
      {GATES.map((gate) => {
        const p = snap(t, gate.at, 0.42);
        const fade = ease(t, gate.at, 0.16);
        return (
          <div
            key={gate.title}
            style={{
              position: 'absolute',
              left: 110,
              top: gate.y,
              width: 860,
              height: 170,
              padding: '24px 30px',
              boxSizing: 'border-box',
              borderRadius: 18,
              background: theme.panel,
              border: `1.5px solid ${theme.panelBorder}`,
              boxShadow: '0 24px 60px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.06)',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              gap: 12,
              opacity: fade,
              transform: `translateX(${(1 - p) * -40}px)`,
            }}
          >
            <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 16}}>
              <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
                <div style={{width: 4, height: 28, borderRadius: 2, background: theme.crimson}} />
                <div style={{fontFamily: theme.sans, fontSize: 31, fontWeight: 800, color: theme.text, letterSpacing: '-0.02em'}}>
                  {gate.title}
                </div>
              </div>
              <RepoBadge repo={gate.repo} size="sm" />
            </div>
            <div style={{fontFamily: theme.mono, fontSize: 20, color: theme.muted, lineHeight: 1.35}}>
              {gate.sub}
            </div>
          </div>
        );
      })}
      {GATES.map((gate, i) => (
        <Beam
          key={gate.title}
          from={{x: 970, y: gate.y + 85}}
          to={{x: 1100, y: BEAM_TARGETS[i]}}
          at={BEAM_TIMES[i]}
          color={theme.crimsonSoft}
        />
      ))}
      <div
        style={{
          opacity: rightFade,
          transform: `translateX(${(1 - rightP) * 48}px)`,
        }}
      >
        <Window title="Execution Handoff · 3-Tier Routing" glyph="agent" x={1100} y={140} w={710} h={570}>
          <div style={{display: 'flex', flexDirection: 'column'}}>
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', height: 32, marginBottom: 14}}>
              <span style={{fontFamily: theme.mono, fontSize: 17, fontWeight: 700, letterSpacing: '0.1em', color: theme.muted}}>
                SDD + TDD ENGINE
              </span>
              <RepoBadge repo="obra/superpowers" size="sm" />
            </div>
            <div style={{display: 'flex', flexDirection: 'column', gap: 14}}>
              {TIERS.map((tier) => (
                <div
                  key={tier.name}
                  style={{
                    height: 78,
                    padding: '0 24px',
                    borderRadius: 14,
                    background: theme.panelElevated,
                    border: `1.5px solid ${theme.panelBorder}`,
                    boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.05)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <div
                    style={{
                      padding: '6px 16px',
                      borderRadius: 999,
                      background: tier.bg,
                      border: `1.5px solid ${tier.color}`,
                      color: tier.color,
                      fontFamily: theme.mono,
                      fontSize: 21,
                      fontWeight: 700,
                    }}
                  >
                    {tier.name}
                  </div>
                  <div style={{fontFamily: theme.sans, fontSize: 27, fontWeight: 700, color: theme.text}}>
                    {tier.role}
                  </div>
                </div>
              ))}
            </div>
            <div
              style={{
                marginTop: 18,
                padding: '16px 22px',
                borderRadius: 12,
                background: '#0d0e13',
                border: `1.5px solid ${theme.crimsonDark}`,
                fontFamily: theme.mono,
                fontSize: 21,
                color: theme.rose,
                whiteSpace: 'nowrap',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                opacity: chipFade,
                transform: `translateY(${(1 - chipP) * 14}px)`,
              }}
            >
              <span style={{color: theme.crimsonSoft}}>&gt; </span>
              kickoff execute the approved plan: …
            </div>
          </div>
        </Window>
      </div>
    </AbsoluteFill>
  );
};
