import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, snap, useT} from '../anim';
import {theme} from '../theme';

const TOOLS = ['Claude Code', 'Cursor', 'Antigravity', 'Codex'];
const CHIPS = ['Markdown', 'YAML', 'Git', 'Obsidian'];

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
      <div style={{position: 'absolute', top: 590, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 28}}>
        {CHIPS.map((chip, i) => {
          const at = 3.0 + i * 0.2;
          const p = snap(t, at, 0.36);
          const fade = ease(t, at, 0.16);
          return (
            <div
              key={chip}
              style={{
                padding: '12px 30px',
                borderRadius: 40,
                background: 'rgba(185, 28, 28, 0.22)',
                border: `2px solid ${theme.crimson}`,
                color: theme.rose,
                fontFamily: theme.mono,
                fontSize: 34,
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
