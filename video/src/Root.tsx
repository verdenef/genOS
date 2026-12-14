import {Composition, Still, staticFile} from 'remotion';
import {Main, type MainProps} from './Main';
import {SCENES} from './script';
import {FPS, HEIGHT, WIDTH} from './theme';
import {Thumbnail} from './Thumbnail';
import {layoutScenes} from './timing';

/** The music is optional and human-supplied, so probe for it before rendering. */
const hasFile = async (path: string): Promise<boolean> => {
  try {
    const response = await fetch(staticFile(path), {method: 'HEAD'});
    return response.ok;
  } catch {
    return false;
  }
};

const defaultProps: MainProps = {hasMusic: false};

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
        const slots = layoutScenes(SCENES, FPS);
        const last = slots[slots.length - 1];
        return {
          durationInFrames: last.from + last.durationInFrames,
          props: {...props, hasMusic: await hasFile('music.mp3')},
        };
      }}
    />
    <Still id="Thumbnail" component={Thumbnail} width={1280} height={720} />
  </>
);
