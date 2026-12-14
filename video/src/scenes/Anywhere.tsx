import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {pop, useT} from '../anim';
import {theme} from '../theme';

const TOOLS = ['Claude Code', 'Cursor', 'Antigravity', 'Codex'];
const CHIPS = ['Markdown', 'YAML', 'Git', 'Obsidian'];

export const Anywhere: FC = () => {
  const {t, fps} = useT();
  const any = pop(t, 1.5, fps);
  return (
    <AbsoluteFill style={{fontFamily: theme.sans}}>
      {TOOLS.map((name, i) => {
        const s = pop(t, 0.3 + i * 0.2, fps);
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
              opacity: Math.min(1, s * 1.5),
              transform: `scale(${interpolate(s, [0, 1], [0.7, 1])})`,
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
          border: `3px dashed ${theme.tealSoft}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: 48,
          fontWeight: 800,
          color: theme.tealSoft,
          opacity: Math.min(1, any * 1.5),
          transform: `scale(${interpolate(any, [0, 1], [0.85, 1])})`,
        }}
      >
        + any agent that can read your repo
      </div>
      <div style={{position: 'absolute', top: 590, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 28}}>
        {CHIPS.map((chip, i) => {
          const s = pop(t, 3.0 + i * 0.2, fps);
          return (
            <div
              key={chip}
              style={{
                padding: '12px 30px',
                borderRadius: 40,
                background: 'rgba(37,99,235,0.18)',
                border: `2px solid ${theme.blue}`,
                color: theme.blueSoft,
                fontFamily: theme.mono,
                fontSize: 34,
                opacity: Math.min(1, s * 1.5),
                transform: `translateY(${(1 - Math.min(1, s)) * 30}px)`,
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
