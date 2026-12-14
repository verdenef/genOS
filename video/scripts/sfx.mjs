// Writes the video's sound effects as deterministic WAV files.
//   npm run sfx                      -> public/sfx/<name>.wav: blips in BLIP.style (from src/script.ts);
//                                       whoosh/pop/tick copied byte for byte from assets/sfx/<name>.wav
//                                       (synthesized only when that source is missing)
//   npm run sfx -- --style chip      -> same, overriding the style
//   npm run sfx -- --check           -> exit 1 listing missing or differing files, else "SFX OK: 7 files"
//   npm run sfx -- --style game      -> blips derived from assets/sfx/type-blip.wav (the human's own sound)
//   npm run sfx -- --samples         -> out/blip-samples/<style>.wav demo line for every style, plus
//                                       game-same.wav and game-varied.wav from the game blip
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {BLIP} from '../src/script.ts';
import {ALL_STYLES, BLIP_STYLES, decodeWav, demoLine, demoLineFromBlips, encodeWav, gameBlips, outputFiles} from './sfx-lib.mjs';

const args = process.argv.slice(2);
const styleFlag = args.indexOf('--style');
const style = styleFlag >= 0 ? args[styleFlag + 1] : BLIP.style;
if (!ALL_STYLES.includes(style)) {
  console.error(`sfx: --style needs one of ${ALL_STYLES.join(', ')} (got ${style === undefined ? 'nothing' : `'${style}'`})`);
  process.exit(1);
}

const loadBlipSource = async () => decodeWav(await readFile(new URL('../assets/sfx/type-blip.wav', import.meta.url))).samples;
const blipSource = style === 'game' || args.includes('--samples') ? await loadBlipSource() : undefined;

async function samples() {
  const dir = new URL('../out/blip-samples/', import.meta.url);
  await mkdir(dir, {recursive: true});
  for (const name of BLIP_STYLES) {
    const url = new URL(`${name}.wav`, dir);
    await writeFile(url, encodeWav(demoLine(name)));
    console.log(fileURLToPath(url));
  }
  const blips = gameBlips(blipSource);
  for (const [name, vary] of [['game-same', false], ['game-varied', true]]) {
    const url = new URL(`${name}.wav`, dir);
    await writeFile(url, encodeWav(demoLineFromBlips(blips, {vary})));
    console.log(fileURLToPath(url));
  }
}

const sfxDir = new URL('../public/sfx/', import.meta.url);
/** assets/sfx/<name>.wav for each beat effect, or undefined when that source is missing. */
const readIfPresent = (url) =>
  readFile(url).catch((error) => {
    if (error.code === 'ENOENT') return undefined;
    throw error;
  });
const readEffectSources = async () =>
  Object.fromEntries(
    await Promise.all(['whoosh', 'pop', 'tick'].map(async (name) => [name, await readIfPresent(new URL(`../assets/sfx/${name}.wav`, import.meta.url))])),
  );
const rendered = async () =>
  Object.entries(outputFiles(style, {blipSource, effectSources: await readEffectSources()})).map(([name, bytes]) => [`${name}.wav`, bytes]);

async function check() {
  const problems = [];
  const files = await rendered();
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
  for (const [file, bytes] of await rendered()) {
    await writeFile(new URL(file, sfxDir), bytes);
    console.log(`public/sfx/${file} (${bytes.length} bytes)`);
  }
}

if (args.includes('--samples')) await samples();
else if (args.includes('--check')) await check();
else await write();
