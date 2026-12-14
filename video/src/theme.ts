import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';

const inter = loadInter('normal', {weights: ['400', '600', '800'], subsets: ['latin']});
const mono = loadMono('normal', {weights: ['400', '700'], subsets: ['latin']});

export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

export const theme = {
  bg: '#0b1020',
  panel: '#121a2e',
  panelBorder: '#24304d',
  text: '#e6ebf5',
  muted: '#8a96b3',
  blue: '#2563eb',
  blueSoft: '#60a5fa',
  teal: '#14b8a6',
  tealSoft: '#5eead4',
  green: '#22c55e',
  red: '#f87171',
  sans: inter.fontFamily,
  mono: mono.fontFamily,
};
