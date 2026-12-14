// Writes the video's sound effects as deterministic WAV files.
//   npm run sfx                      -> public/sfx/<name>.wav in BLIP.style (from src/script.ts)
//   npm run sfx -- --style chip      -> same, overriding the style
//   npm run sfx -- --check           -> exit 1 listing missing or differing files, else "SFX OK: 7 files"
//   npm run sfx -- --samples         -> out/blip-samples/<style>.wav demo line for every style
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {BLIP} from '../src/script.ts';
import {BLIP_STYLES, demoLine, encodeWav, sfxFiles} from './sfx-lib.mjs';

const args = process.argv.slice(2);
const styleFlag = args.indexOf('--style');
const style = styleFlag >= 0 ? args[styleFlag + 1] : BLIP.style;

async function samples() {
  const dir = new URL('../out/blip-samples/', import.meta.url);
  await mkdir(dir, {recursive: true});
  for (const name of BLIP_STYLES) {
    const url = new URL(`${name}.wav`, dir);
    await writeFile(url, encodeWav(demoLine(name)));
    console.log(fileURLToPath(url));
  }
}

const sfxDir = new URL('../public/sfx/', import.meta.url);
const rendered = () => Object.entries(sfxFiles(style)).map(([name, samples]) => [`${name}.wav`, encodeWav(samples)]);

async function check() {
  const problems = [];
  const files = rendered();
  for (const [file, bytes] of files) {
    const onDisk = await readFile(new URL(file, sfxDir)).catch(() => null);
    if (!onDisk) problems.push(`missing: public/sfx/${file}`);
    else if (!onDisk.equals(bytes)) problems.push(`differs: public/sfx/${file}`);
  }
  if (problems.length) {
    console.error(`SFX out of date (style ${style}); run npm run sfx:\n  ${problems.join('\n  ')}`);
    process.exit(1);
  }
  console.log(`SFX OK: ${files.length} files`);
}

async function write() {
  await mkdir(sfxDir, {recursive: true});
  for (const [file, bytes] of rendered()) {
    await writeFile(new URL(file, sfxDir), bytes);
    console.log(`public/sfx/${file} (${bytes.length} bytes)`);
  }
}

if (args.includes('--samples')) await samples();
else if (args.includes('--check')) await check();
else await write();
