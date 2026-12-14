import type {FC, ReactNode} from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import {ease, snap, useT} from '../anim';

/** Every scene settles cleanly in on entry and dissolves gracefully at its tail. */
export const SceneShell: FC<{children: ReactNode}> = ({children}) => {
  const {t} = useT();
  const {fps, durationInFrames} = useVideoConfig();
  const dur = durationInFrames / fps;
  const enter = snap(t, 0, 0.32);
  const enterFade = ease(t, 0, 0.22);
  const exit = ease(t, Math.max(0, dur - 0.22), 0.22);
  const opacity = enterFade * (1 - exit);
  const translateY = (1 - enter) * 14 - exit * 10;
  const scale = 0.988 + 0.012 * enter;
  const blur = (1 - enter) * 4 + exit * 3;

  return (
    <AbsoluteFill
      style={{
        opacity,
        transform: `translateY(${translateY.toFixed(2)}px) scale(${scale.toFixed(4)})`,
        filter: blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : undefined,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
