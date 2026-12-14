import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';

const inter = loadInter('normal', {weights: ['400', '600', '800'], subsets: ['latin']});
const mono = loadMono('normal', {weights: ['400', '700'], subsets: ['latin']});

export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

export const theme = {
  bg: '#0b0608',
  panel: '#150b0e',
  panelBorder: '#3a1a22',
  dot: '#4f2530',
  text: '#f6edef',
  muted: '#a3858e',
  crimson: '#dc2626',
  crimsonDark: '#991b1b',
  crimsonSoft: '#f87171',
  rose: '#fda4af',
  green: '#22c55e',
  red: '#fb7185',
  sans: inter.fontFamily,
  mono: mono.fontFamily,
};
