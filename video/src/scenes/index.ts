import type {FC} from 'react';
import type {SceneId} from '../script';
import {Anywhere} from './Anywhere';
import {Build} from './Build';
import {Cta} from './Cta';
import {Handoff} from './Handoff';
import {Hook} from './Hook';
import {Kickoff} from './Kickoff';
import {Reveal} from './Reveal';
import {Shutdown} from './Shutdown';

export const SCENE_COMPONENTS: Record<SceneId, FC> = {
  hook: Hook,
  reveal: Reveal,
  kickoff: Kickoff,
  build: Build,
  shutdown: Shutdown,
  handoff: Handoff,
  anywhere: Anywhere,
  cta: Cta,
};
