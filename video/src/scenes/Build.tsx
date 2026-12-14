import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, snap, useT} from '../anim';
import {PlanCard} from '../components/PlanCard';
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
  const badgeP = snap(t, 4.2, 0.38);
  const badgeFade = ease(t, 4.2, 0.16);
  const scroll = ease(t, 5.0, 4.0) * MAX_SCROLL;
  return (
    <AbsoluteFill>
      <PlanCard x={180} y={150} w={820} tasks={PLAN_TASKS} at={-1} ticks={[1.0, 2.0, 3.0, Infinity]} />
      <div
        style={{
          position: 'absolute',
          left: 180,
          top: 560,
          padding: '16px 28px',
          borderRadius: 14,
          background: 'linear-gradient(135deg, rgba(26, 28, 36, 0.96), rgba(12, 30, 26, 0.96))',
          border: `2px solid ${theme.green}`,
          boxShadow: '0 14px 36px rgba(0,0,0,0.45), 0 0 24px rgba(52,211,153,0.18)',
          color: theme.green,
          fontFamily: theme.sans,
          fontSize: 34,
          fontWeight: 700,
          letterSpacing: '-0.01em',
          opacity: badgeFade,
          transform: `translateY(${(1 - badgeP) * 16}px)`,
        }}
      >
        ✓ 12 tests passed
      </div>
      <Window title="auth.ts" x={1100} y={150} w={740} h={WINDOW_H}>
        <div style={{height: VISIBLE_H, overflow: 'hidden'}}>
        <div style={{transform: `translateY(${-scroll}px)`, fontFamily: theme.mono, fontSize: FONT_SIZE, lineHeight: LINE_HEIGHT, opacity: ease(t, 4.8, 0.3)}}>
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
