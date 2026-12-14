import type {FC, ReactNode} from 'react';
import {theme} from '../theme';
import {HudGlyph, type GlyphKind} from './HudGlyph';

/** A generic app window: dark panel, three neutral dots, centered text title (with optional HUD glyph). No product chrome. */
export const Window: FC<{title: string; glyph?: GlyphKind; x: number; y: number; w: number; h: number; highlight?: number; children?: ReactNode}> = ({
  title,
  glyph,
  x,
  y,
  w,
  h,
  highlight = 0,
  children,
}) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      width: w,
      height: h,
      background: theme.panel,
      border: `2px solid ${highlight > 0 ? theme.crimsonSoft : theme.panelBorder}`,
      borderRadius: 18,
      overflow: 'hidden',
      boxShadow: `0 30px 80px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.06), 0 0 ${40 * highlight}px rgba(239,35,60,${0.5 * highlight})`,
    }}
  >
    <div style={{height: 52, display: 'flex', alignItems: 'center', padding: '0 20px', background: 'rgba(255,255,255,0.025)', borderBottom: `1px solid ${theme.panelBorder}`}}>
      <div style={{display: 'flex', gap: 10}}>
        {[0, 1, 2].map((i) => (
          <div key={i} style={{width: 14, height: 14, borderRadius: 7, background: theme.dot}} />
        ))}
      </div>
      <div
        style={{
          flex: 1,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 10,
          marginRight: 62,
          fontFamily: theme.sans,
          fontSize: 22,
          color: theme.muted,
        }}
      >
        {glyph ? <HudGlyph kind={glyph} size={19} color={theme.crimsonSoft} /> : null}
        <span>{title}</span>
      </div>
    </div>
    <div style={{padding: 28}}>{children}</div>
  </div>
);
