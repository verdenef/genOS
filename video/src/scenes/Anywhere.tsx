import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, snap, useT} from '../anim';
import {theme} from '../theme';

const TOOLS = ['Claude Code', 'Cursor', 'Antigravity', 'Codex'];
const CHIPS = ['Markdown', 'YAML', 'Git', 'Obsidian', '7 Stack Profiles'] as const;

export const Anywhere: FC = () => {
  const {t} = useT();
  const anyP = snap(t, 1.5, 0.42);
  const anyFade = ease(t, 1.5, 0.18);
  return (
    <AbsoluteFill style={{fontFamily: theme.sans}}>
      {TOOLS.map((name, i) => {
        const at = 0.3 + i * 0.2;
        const p = snap(t, at, 0.4);
        const fade = ease(t, at, 0.16);
        return (
          <div
            key={name}
            style={{
              position: 'absolute',
              left: 220 + i * 380,
              top: 200,
              width: 340,
              height: 150,
              borderRadius: 20,
              background: theme.panel,
              border: `2px solid ${theme.panelBorder}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: 42,
              fontWeight: 800,
              color: theme.text,
              opacity: fade,
              transform: `translateY(${(1 - p) * 22}px) scale(${interpolate(p, [0, 1], [0.97, 1])})`,
            }}
          >
            {name}
          </div>
        );
      })}
      <div
        style={{
          position: 'absolute',
          left: 220,
          top: 390,
          width: 1480,
          height: 130,
          borderRadius: 20,
          border: `3px dashed ${theme.crimsonSoft}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: 48,
          fontWeight: 800,
          color: theme.crimsonSoft,
          opacity: anyFade,
          transform: `translateY(${(1 - anyP) * 22}px) scale(${interpolate(anyP, [0, 1], [0.97, 1])})`,
        }}
      >
        + any agent that can read your repo
      </div>
      <div style={{position: 'absolute', top: 590, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 24}}>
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
    </AbsoluteFill>
  );
};
