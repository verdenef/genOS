import {execFileSync} from 'node:child_process';
import {readFile} from 'node:fs/promises';
import {PADDING, SCENES} from '../src/script.ts';
import {layoutScenes} from '../src/timing.ts';

const manifest = JSON.parse(await readFile(new URL('../public/voice/manifest.json', import.meta.url), 'utf8'));
for (const slot of layoutScenes(SCENES, manifest, 30, PADDING)) {
  const frame = slot.from + Math.floor(slot.durationInFrames * 0.7);
  console.log(`${slot.id}: frame ${frame}`);
  execFileSync('npx', ['remotion', 'still', 'GenosShowcase', `out/stills/${slot.id}.png`, `--frame=${frame}`], {
    stdio: 'inherit',
    shell: process.platform === 'win32',
  });
}
