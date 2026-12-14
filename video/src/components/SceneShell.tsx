import type {FC, ReactNode} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, useT} from '../anim';

/** Every scene fades and settles in over its first quarter second. */
export const SceneShell: FC<{children: ReactNode}> = ({children}) => {
  const {t} = useT();
  const p = ease(t, 0, 0.25);
  return <AbsoluteFill style={{opacity: p, transform: `scale(${1.02 - 0.02 * p})`}}>{children}</AbsoluteFill>;
};
