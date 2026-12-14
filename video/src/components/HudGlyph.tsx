import type {FC} from 'react';
import {theme} from '../theme';

export type GlyphKind = 'cli' | 'planner' | 'ide' | 'agent' | 'codex' | 'graph' | 'repo' | 'shield';

/** Bespoke thin-stroke geometric HUD glyphs — zero proprietary product icons or logos. */
export const HudGlyph: FC<{kind: GlyphKind; size?: number; color?: string}> = ({
  kind,
  size = 20,
  color = theme.crimsonSoft,
}) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 24 24"
    fill="none"
    stroke={color}
    strokeWidth={1.85}
    strokeLinecap="round"
    strokeLinejoin="round"
    style={{display: 'block', flexShrink: 0}}
  >
    {kind === 'cli' && (
      <>
        <path d="M 5 7 L 11 12 L 5 17" />
        <path d="M 13 17 L 19 17" />
      </>
    )}
    {kind === 'planner' && (
      <path d="M 12 2.5 L 14.6 9.4 L 21.5 12 L 14.6 14.6 L 12 21.5 L 9.4 14.6 L 2.5 12 L 9.4 9.4 Z" />
    )}
    {kind === 'ide' && (
      <>
        <rect x={3} y={4} width={18} height={16} rx={3} />
        <path d="M 9 4 L 9 20" />
        <path d="M 13 9.5 L 17.5 9.5" />
        <path d="M 13 13.5 L 16 13.5" />
      </>
    )}
    {kind === 'agent' && (
      <>
        <circle cx={12} cy={12} r={2.6} />
        <path d="M 12 3.5 A 8.5 8.5 0 0 1 20.5 12" />
        <path d="M 12 20.5 A 8.5 8.5 0 0 1 3.5 12" />
        <circle cx={12} cy={3.5} r={1.3} fill={color} />
        <circle cx={12} cy={20.5} r={1.3} fill={color} />
      </>
    )}
    {kind === 'codex' && (
      <>
        <path d="M 8 7.5 L 3.5 12 L 8 16.5" />
        <path d="M 16 7.5 L 20.5 12 L 16 16.5" />
        <path d="M 13.5 5.5 L 10.5 18.5" />
      </>
    )}
    {kind === 'graph' && (
      <>
        <path d="M 6.5 7.5 L 17.5 7.5 L 12 17.5 Z" />
        <circle cx={6.5} cy={7.5} r={2.3} fill={theme.panel} />
        <circle cx={17.5} cy={7.5} r={2.3} fill={theme.panel} />
        <circle cx={12} cy={17.5} r={2.3} fill={theme.panel} />
      </>
    )}
    {kind === 'repo' && (
      <>
        <path d="M 7 8 C 7 12.5, 12 11.5, 12 15.5" />
        <path d="M 17 8 C 17 12.5, 12 11.5, 12 15.5" />
        <circle cx={7} cy={6} r={2.2} fill={theme.panel} />
        <circle cx={17} cy={6} r={2.2} fill={theme.panel} />
        <circle cx={12} cy={18} r={2.2} fill={theme.panel} />
      </>
    )}
    {kind === 'shield' && (
      <path d="M 12 3 L 19.5 6.5 L 19.5 12.5 C 19.5 17 16.2 20 12 21.5 C 7.8 20 4.5 17 4.5 12.5 L 4.5 6.5 Z" />
    )}
  </svg>
);

/** Compact third-party OSS repository credit pill (`owner/repo`). */
export const RepoBadge: FC<{repo: string; size?: 'sm' | 'md'}> = ({repo, size = 'md'}) => (
  <div
    style={{
      display: 'inline-flex',
      alignItems: 'center',
      gap: 8,
      padding: size === 'sm' ? '5px 12px' : '7px 15px',
      borderRadius: 999,
      background: 'rgba(239, 35, 60, 0.12)',
      border: '1px solid rgba(255, 59, 92, 0.42)',
      fontFamily: theme.mono,
      fontSize: size === 'sm' ? 16 : 18,
      fontWeight: 700,
      color: theme.rose,
      whiteSpace: 'nowrap',
      flexShrink: 0,
    }}
  >
    <HudGlyph kind="repo" size={size === 'sm' ? 15 : 17} color={theme.crimsonSoft} />
    <span>{repo}</span>
  </div>
);
