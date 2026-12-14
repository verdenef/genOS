import type {FC} from 'react';
import {ease, typed, useT} from '../anim';
import {theme} from '../theme';
import type {GlyphKind} from './HudGlyph';
import {Window} from './Window';

export type TermLine = {at: number; text: string; kind: 'cmd' | 'out' | 'ok'};

/** A Window whose body shows commands typing out and output lines fading in. */
export const Terminal: FC<{title: string; glyph?: GlyphKind; lines: TermLine[]; x: number; y: number; w: number; h: number; highlight?: number}> = ({
  title,
  lines,
  ...frame
}) => {
  const {t} = useT();
  return (
    <Window title={title} {...frame}>
      <div style={{fontFamily: theme.mono, fontSize: 30, lineHeight: 1.6, color: theme.text}}>
        {lines
          .filter((line) => t >= line.at)
          .map((line, i) => {
            if (line.kind === 'cmd') {
              const shown = typed(line.text, t, line.at);
              const typing = shown.length < line.text.length;
              return (
                <div key={i}>
                  <span style={{color: theme.crimsonSoft}}>{'> '}</span>
                  {shown}
                  {typing ? <span style={{color: theme.crimsonSoft}}>▍</span> : null}
                </div>
              );
            }
            return (
              <div key={i} style={{opacity: ease(t, line.at, 0.3), color: line.kind === 'ok' ? theme.green : theme.muted}}>
                {line.kind === 'ok' ? '✓ ' : ''}
                {line.text}
              </div>
            );
          })}
      </div>
    </Window>
  );
};
