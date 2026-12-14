import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, snap, useT} from '../anim';
import {HudGlyph, type GlyphKind} from '../components/HudGlyph';
import {theme} from '../theme';

const TOOLS: {name: string; glyph: GlyphKind}[] = [
  {name: 'Claude Code', glyph: 'cli'},
  {name: 'Cursor', glyph: 'ide'},
  {name: 'Antigravity', glyph: 'agent'},
  {name: 'Codex', glyph: 'codex'},
];
const CHIPS = ['Markdown', 'YAML', 'Git', 'Obsidian', '7 Stack Profiles'] as const;
const PROFILES = [
  'web-fullstack',
  'backend-services',
  'mobile',
  'ai-data',
  'cli-system',
  'gamedev',
  'academic-research',
] as const;

export const Anywhere: FC = () => {
  const {t} = useT();
  const anyP = snap(t, 1.5, 0.42);
  const anyFade = ease(t, 1.5, 0.18);

  return (
    <AbsoluteFill style={{fontFamily: theme.sans}}>
      {TOOLS.map((tool, i) => {
        const at = 0.3 + i * 0.2;
        const p = snap(t, at, 0.4);
        const fade = ease(t, at, 0.16);
        return (
          <div
            key={tool.name}
            style={{
              position: 'absolute',
              left: 220 + i * 380,
              top: 150,
              width: 340,
              height: 156,
              borderRadius: 20,
              background: theme.panel,
              border: `2px solid ${theme.panelBorder}`,
              boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.05)',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 12,
              fontSize: 40,
              fontWeight: 800,
              color: theme.text,
              opacity: fade,
              transform: `translateY(${(1 - p) * 22}px) scale(${interpolate(p, [0, 1], [0.97, 1])})`,
            }}
          >
            <HudGlyph kind={tool.glyph} size={30} color={theme.crimsonSoft} />
            <span>{tool.name}</span>
          </div>
        );
      })}
      <div
        style={{
          position: 'absolute',
          left: 220,
          top: 338,
          width: 1480,
          height: 118,
          borderRadius: 20,
          border: `3px dashed ${theme.crimsonSoft}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: 46,
          fontWeight: 800,
          color: theme.crimsonSoft,
          opacity: anyFade,
          transform: `translateY(${(1 - anyP) * 22}px) scale(${interpolate(anyP, [0, 1], [0.97, 1])})`,
        }}
      >
        + any agent that can read your repo
      </div>
      <div style={{position: 'absolute', top: 492, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 24}}>
        {CHIPS.map((chip, i) => {
          const isHighlight = chip === '7 Stack Profiles';
          const at = isHighlight ? 4.0 : 3.0 + i * 0.2;
          const p = snap(t, at, 0.36);
          const fade = ease(t, at, 0.16);
          return (
            <div
              key={chip}
              style={{
                padding: '12px 28px',
                borderRadius: 40,
                background: isHighlight ? 'rgba(239, 35, 60, 0.24)' : 'rgba(153, 27, 27, 0.2)',
                border: `2px solid ${isHighlight ? theme.crimsonSoft : theme.crimson}`,
                boxShadow: isHighlight ? '0 0 26px rgba(239, 35, 60, 0.36)' : 'none',
                color: isHighlight ? theme.text : theme.rose,
                fontFamily: theme.mono,
                fontSize: 32,
                fontWeight: isHighlight ? 700 : 400,
                opacity: fade,
                transform: `translateY(${(1 - p) * 22}px) scale(${interpolate(p, [0, 1], [0.97, 1])})`,
              }}
            >
              {chip}
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', top: 598, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 12}}>
        {PROFILES.map((profile, i) => {
          const at = 5.2 + i * 0.07;
          const p = snap(t, at, 0.34);
          const fade = ease(t, at, 0.14);
          return (
            <div
              key={profile}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 8,
                padding: '9px 15px',
                borderRadius: 10,
                background: theme.panelElevated,
                border: `1.5px solid ${theme.panelBorder}`,
                boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.04)',
                fontFamily: theme.mono,
                fontSize: 18,
                color: theme.muted,
                whiteSpace: 'nowrap',
                opacity: fade,
                transform: `translateY(${(1 - p) * 14}px)`,
              }}
            >
              <span style={{width: 6, height: 6, borderRadius: 3, background: theme.crimsonSoft}} />
              <span>{profile}</span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
