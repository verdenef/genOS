import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';

const inter = loadInter('normal', {weights: ['400', '600', '800'], subsets: ['latin']});
const mono = loadMono('normal', {weights: ['400', '700'], subsets: ['latin']});

export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

export const theme = {
  bg: '#09090c',
  panel: '#121318',
  panelElevated: '#1a1c24',
  panelBorder: '#282b37',
  dot: '#3d4152',
  text: '#f4f5f8',
  muted: '#9499ad',
  crimson: '#ef233c',
  crimsonDark: '#991b1b',
  crimsonSoft: '#ff3b5c',
  rose: '#ffe4e8',
  green: '#34d399',
  red: '#fb7185',
  sans: inter.fontFamily,
  mono: mono.fontFamily,
};
