import type {FC} from 'react';
import type {SceneId} from '../script';
import {Anywhere} from './Anywhere';
import {Build} from './Build';
import {Cta} from './Cta';
import {Digest} from './Digest';
import {Handoff} from './Handoff';
import {Hook} from './Hook';
import {Kickoff} from './Kickoff';
import {Reveal} from './Reveal';
import {Shield} from './Shield';
import {Shutdown} from './Shutdown';
import {Stack} from './Stack';

export const SCENE_COMPONENTS: Record<SceneId, FC> = {
  hook: Hook,
  reveal: Reveal,
  digest: Digest,
  kickoff: Kickoff,
  stack: Stack,
  build: Build,
  shutdown: Shutdown,
  handoff: Handoff,
  shield: Shield,
  anywhere: Anywhere,
  cta: Cta,
};
