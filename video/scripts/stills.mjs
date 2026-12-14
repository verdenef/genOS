import {execFileSync} from 'node:child_process';
import {SCENES} from '../src/script.ts';
import {layoutScenes} from '../src/timing.ts';

for (const slot of layoutScenes(SCENES, 30)) {
  const frame = slot.from + Math.floor(slot.durationInFrames * 0.7);
  console.log(`${slot.id}: frame ${frame}`);
  execFileSync('npx', ['remotion', 'still', 'GenosShowcase', `out/stills/${slot.id}.png`, `--frame=${frame}`], {
    stdio: 'inherit',
    shell: process.platform === 'win32',
  });
}
