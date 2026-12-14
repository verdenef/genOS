import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, pop, useT} from '../anim';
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
  const {t, fps} = useT();
  const badge = pop(t, 4.2, fps);
  const scroll = ease(t, 5.0, 4.0) * MAX_SCROLL;
  return (
    <AbsoluteFill>
      <PlanCard x={180} y={150} w={820} tasks={PLAN_TASKS} at={-1} ticks={[1.0, 2.0, 3.0, Infinity]} />
      <div
        style={{
          position: 'absolute',
          left: 180,
          top: 560,
          padding: '16px 30px',
          borderRadius: 40,
          background: 'rgba(34,197,94,0.15)',
          border: `3px solid ${theme.green}`,
          color: theme.green,
          fontFamily: theme.sans,
          fontSize: 44,
          fontWeight: 800,
          opacity: Math.min(1, badge * 1.5),
          transform: `scale(${interpolate(badge, [0, 1], [0.5, 1])})`,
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
