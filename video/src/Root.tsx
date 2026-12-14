import {Composition, Still, staticFile} from 'remotion';
import manifestJson from '../public/voice/manifest.json';
import {Main, type MainProps} from './Main';
import {PADDING, SCENES, type SfxName} from './script';
import {FPS, HEIGHT, WIDTH} from './theme';
import {Thumbnail} from './Thumbnail';
import {layoutScenes, type Manifest} from './timing';

const manifest = manifestJson as Manifest;
const SFX_NAMES: SfxName[] = ['whoosh', 'pop', 'tick'];

const hasFile = async (path: string): Promise<boolean> => {
  try {
    const response = await fetch(staticFile(path), {method: 'HEAD'});
    return response.ok;
  } catch {
    return false;
  }
};

const defaultProps: MainProps = {hasMusic: false, sfx: []};

export const Root = () => (
  <>
    <Composition
      id="GenosShowcase"
      component={Main}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
      durationInFrames={1}
      defaultProps={defaultProps}
      calculateMetadata={async ({props}) => {
        const slots = layoutScenes(SCENES, manifest, FPS, PADDING);
        const last = slots[slots.length - 1];
        const present = await Promise.all(SFX_NAMES.map((name) => hasFile(`sfx/${name}.mp3`)));
        return {
          durationInFrames: last.from + last.durationInFrames,
          props: {...props, hasMusic: await hasFile('music.mp3'), sfx: SFX_NAMES.filter((_, i) => present[i])},
        };
      }}
    />
    <Still id="Thumbnail" component={Thumbnail} width={1280} height={720} />
  </>
);
