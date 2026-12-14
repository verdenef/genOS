import {AbsoluteFill, Composition} from 'remotion';
import {FPS, HEIGHT, WIDTH, theme} from './theme';

const Blank = () => <AbsoluteFill style={{background: theme.bg}} />;

export const Root = () => (
  <Composition id="GenosShowcase" component={Blank} fps={FPS} width={WIDTH} height={HEIGHT} durationInFrames={FPS} />
);
