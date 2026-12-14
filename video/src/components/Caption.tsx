import type {FC} from 'react';
import {useT} from '../anim';
import {activeChunk, chunkWords} from '../captions';
import {theme} from '../theme';
import type {Word} from '../timing';

/** Burned-in caption line at the bottom; the current word is highlighted. */
export const Caption: FC<{words: Word[]}> = ({words}) => {
  const {t} = useT();
  const active = activeChunk(chunkWords(words, 6), t);
  if (!active) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 64, textAlign: 'center'}}>
      <div
        style={{
          display: 'inline-block',
          padding: '14px 28px',
          borderRadius: 16,
          background: 'rgba(11,16,32,0.78)',
          fontFamily: theme.sans,
          fontSize: 54,
          fontWeight: 800,
          lineHeight: 1.25,
        }}
      >
        {active.chunk.map((word, i) => (
          <span
            key={`${word.start}-${word.text}`}
            style={{
              marginRight: i < active.chunk.length - 1 ? 16 : 0,
              padding: '0 8px',
              borderRadius: 10,
              color: i === active.index ? theme.bg : i < active.index ? theme.text : theme.muted,
              background: i === active.index ? theme.tealSoft : 'transparent',
            }}
          >
            {word.text}
          </span>
        ))}
      </div>
    </div>
  );
};
