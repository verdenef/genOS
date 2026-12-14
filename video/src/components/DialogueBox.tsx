import type {FC} from 'react';
import {useT} from '../anim';
import {DIALOGUE_BOX as BOX, boxOpacity, typedCount, type TypedChar} from '../dialogue';
import {theme} from '../theme';

/**
 * Game-style dialogue box in the bottom band: the line types in letter by letter behind a soft cursor,
 * then stays still until the box fades out at the end of the scene.
 */
export const DialogueBox: FC<{schedule: TypedChar[]; startSeconds: number; sceneSeconds: number}> = ({
  schedule,
  startSeconds,
  sceneSeconds,
}) => {
  const {t} = useT();
  const opacity = boxOpacity(t, startSeconds, sceneSeconds);
  if (opacity <= 0) return null;
  const count = typedCount(schedule, t);
  const typing = count < schedule.length;
  const rise = (1 - boxOpacity(t, startSeconds, Infinity)) * 10;
  const cursorGlow = 0.6 + 0.3 * Math.cos(2 * Math.PI * 1.6 * t);

  return (
    <div
      style={{
        position: 'absolute',
        left: BOX.left,
        width: BOX.width,
        bottom: BOX.bottom,
        boxSizing: 'border-box',
        padding: `${BOX.paddingY}px ${BOX.paddingX}px`,
        borderRadius: BOX.radius,
        border: `${BOX.border}px solid ${theme.panelBorder}`,
        background: 'linear-gradient(180deg, rgba(26,28,36,0.96) 0%, rgba(16,17,23,0.96) 100%)',
        boxShadow: '0 18px 48px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.05)',
        opacity,
        transform: `translateY(${rise}px)`,
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 26,
          bottom: 26,
          width: 4,
          borderRadius: '0 3px 3px 0',
          background: theme.crimson,
          opacity: 0.85,
        }}
      />
      <div
        style={{
          fontFamily: theme.sans,
          fontSize: BOX.fontSize,
          fontWeight: 600,
          lineHeight: BOX.lineHeight,
          letterSpacing: '-0.005em',
          color: theme.text,
          textAlign: 'left',
          whiteSpace: 'nowrap',
        }}
      >
        {schedule
          .slice(0, count)
          .map((c) => c.char)
          .join('')}
        {typing ? (
          <span
            style={{
              display: 'inline-block',
              width: '0.2em',
              height: '0.78em',
              marginLeft: '0.08em',
              verticalAlign: '-0.06em',
              borderRadius: 3,
              background: theme.crimsonSoft,
              opacity: cursorGlow,
            }}
          />
        ) : null}
      </div>
    </div>
  );
};
