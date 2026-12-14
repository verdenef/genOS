import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, snap, useT} from '../anim';
import {RepoBadge} from '../components/HudGlyph';
import {PlanCard} from '../components/PlanCard';
import {Stamp} from '../components/Stamp';
import {Window} from '../components/Window';
import {theme} from '../theme';
import {PLAN_TASKS} from './Kickoff';

const DIFF = [
  '+ export async function login(user, pass) {',
  '+   const account = await accounts.find(user);',
  '+   if (!account) throw new AuthError("unknown");',
  '+   await verify(pass, account.hash);',
  '+   return sessions.create(account.id);',
  '+ }',
  '- const session = globalSession;',
  '+ const session = sessions.current();',
  '+ test("login rejects a wrong password", …)',
  '+ test("login creates a session", …)',
  '+ test("logout clears the session", …)',
  '+ export function logout(id) {',
  '+   return sessions.end(id);',
  '+ }',
];

const FONT_SIZE = 22;
const LINE_HEIGHT = 1.7;
const WINDOW_H = 600;
const TITLE_BAR = 52;
const TITLE_BORDER = 1;
const BODY_PADDING = 28;
const OUTER_BORDER = 2;
const VISIBLE_H = WINDOW_H - TITLE_BAR - TITLE_BORDER - BODY_PADDING * 2 - OUTER_BORDER * 2;
const CONTENT_H = DIFF.length * FONT_SIZE * LINE_HEIGHT;
const MAX_SCROLL = Math.max(0, CONTENT_H - VISIBLE_H);

export const Build: FC = () => {
  const {t} = useT();
  const builderP = snap(t, 0.8, 0.38);
  const builderFade = ease(t, 0.8, 0.16);
  const attrP = snap(t, 1.0, 0.36);
  const attrFade = ease(t, 1.0, 0.16);
  const qaP = snap(t, 6.2, 0.38);
  const qaFade = ease(t, 6.2, 0.16);
  const scroll = ease(t, 2.6, 6.2) * MAX_SCROLL;

  return (
    <AbsoluteFill>
      <PlanCard x={180} y={140} w={820} tasks={PLAN_TASKS} at={-1} ticks={[1.5, 2.9, 4.3, 5.7]} />
      <div
        style={{
          position: 'absolute',
          left: 180,
          top: 486,
          padding: '13px 22px',
          borderRadius: 12,
          background: theme.panelElevated,
          border: `1.5px solid ${theme.crimsonSoft}`,
          boxShadow: '0 14px 36px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.06)',
          color: theme.text,
          fontFamily: theme.mono,
          fontSize: 21,
          fontWeight: 700,
          opacity: builderFade,
          transform: `translateY(${(1 - builderP) * 14}px)`,
        }}
      >
        Builder · Balanced Tier (TDD)
      </div>
      <div
        style={{
          position: 'absolute',
          left: 620,
          top: 486,
          width: 380,
          boxSizing: 'border-box',
          textAlign: 'center',
          padding: '13px 22px',
          borderRadius: 12,
          background: 'linear-gradient(135deg, rgba(26, 28, 36, 0.96), rgba(12, 30, 26, 0.96))',
          border: `1.5px solid ${theme.green}`,
          boxShadow: '0 14px 36px rgba(0,0,0,0.45), 0 0 20px rgba(52,211,153,0.16)',
          color: theme.green,
          fontFamily: theme.mono,
          fontSize: 21,
          fontWeight: 700,
          opacity: qaFade,
          transform: `translateY(${(1 - qaP) * 14}px)`,
        }}
      >
        QA Auditor · Review ✓
      </div>
      <div
        style={{
          position: 'absolute',
          left: 180,
          top: 558,
          width: 820,
          display: 'flex',
          alignItems: 'center',
          gap: 16,
          opacity: attrFade,
          transform: `translateY(${(1 - attrP) * 12}px)`,
        }}
      >
        <RepoBadge repo="obra/superpowers" />
        <span style={{fontFamily: theme.mono, fontSize: 19, color: theme.muted}}>
          Subagent TDD · Spec & Code Review Gates
        </span>
      </div>
      <Stamp text="12 tests passed · QA Approved ✓" at={7.4} x={180} y={622} w={820} />
      <Window title="auth.ts" glyph="ide" x={1100} y={140} w={740} h={WINDOW_H}>
        <div style={{height: VISIBLE_H, overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${-scroll}px)`,
              fontFamily: theme.mono,
              fontSize: FONT_SIZE,
              lineHeight: LINE_HEIGHT,
              opacity: ease(t, 2.0, 0.35),
            }}
          >
            {DIFF.map((line, i) => (
              <div key={i} style={{color: line.startsWith('-') ? theme.red : theme.green, whiteSpace: 'pre'}}>
                {line}
              </div>
            ))}
          </div>
        </div>
      </Window>
    </AbsoluteFill>
  );
};
