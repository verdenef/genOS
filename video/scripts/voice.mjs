import {access, mkdir, readdir, readFile, unlink, writeFile} from 'node:fs/promises';
import {PADDING, SCENES, VOICE_SETTINGS} from '../src/script.ts';
import {alignmentToWords, clipDuration, sceneHash, staleSceneIds} from './voice-lib.mjs';

const publicDir = new URL('../public/', import.meta.url);
const voiceDir = new URL('voice/', publicDir);
const manifestUrl = new URL('manifest.json', voiceDir);
const exists = (url) => access(url).then(() => true, () => false);

async function loadManifest() {
  try {
    return JSON.parse(await readFile(manifestUrl, 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return {voiceId: null, modelId: null, scenes: {}};
    throw error;
  }
}

const saveManifest = (manifest) => writeFile(manifestUrl, JSON.stringify(manifest, null, 2) + '\n');

async function staleWithMissingFiles(manifest) {
  const stale = staleSceneIds(SCENES, manifest, VOICE_SETTINGS);
  for (const scene of SCENES) {
    const entry = manifest.scenes[scene.id];
    if (entry && !stale.includes(scene.id) && !(await exists(new URL(entry.file, publicDir)))) stale.push(scene.id);
  }
  return stale;
}

async function check() {
  const manifest = await loadManifest();
  const stale = await staleWithMissingFiles(manifest);
  if (stale.length > 0) {
    console.error(`Voice cache out of date for: ${stale.join(', ')}. Run: npm run voice`);
    process.exit(1);
  }
  const total = SCENES.reduce(
    (sum, s) => sum + Math.max(s.targetSeconds, PADDING.leadSeconds + manifest.scenes[s.id].durationSeconds + PADDING.tailSeconds),
    0,
  );
  console.log(`Voice cache OK: ${SCENES.length} scenes, about ${total.toFixed(1)} s of video.`);
}

async function generate() {
  const key = process.env.ELEVENLABS_API_KEY;
  const voiceId = process.env.ELEVENLABS_VOICE_ID;
  const modelId = process.env.ELEVENLABS_MODEL_ID || 'eleven_multilingual_v2';
  if (!key || !voiceId) {
    console.error('Set ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID in the environment first.');
    process.exit(1);
  }

  let manifest = await loadManifest();
  if (manifest.voiceId !== voiceId || manifest.modelId !== modelId) manifest = {voiceId, modelId, scenes: {}};
  for (const id of Object.keys(manifest.scenes)) {
    if (!SCENES.some((s) => s.id === id)) delete manifest.scenes[id];
  }
  await mkdir(voiceDir, {recursive: true});

  const stale = await staleWithMissingFiles(manifest);
  for (const scene of SCENES.filter((s) => stale.includes(s.id))) {
    const hash = sceneHash({narration: scene.narration, voiceId, modelId, voiceSettings: VOICE_SETTINGS});
    const response = await fetch(
      `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}/with-timestamps?output_format=mp3_44100_128`,
      {
        method: 'POST',
        headers: {'xi-api-key': key, 'Content-Type': 'application/json'},
        body: JSON.stringify({text: scene.narration, model_id: modelId, voice_settings: VOICE_SETTINGS}),
      },
    );
    if (!response.ok) {
      console.error(`ElevenLabs returned ${response.status} for scene "${scene.id}": ${await response.text()}`);
      process.exit(1);
    }
    const body = await response.json();
    const alignment = body.alignment ?? body.normalized_alignment;
    if (!alignment) {
      console.error(`ElevenLabs returned no alignment for scene "${scene.id}".`);
      process.exit(1);
    }
    const file = `voice/${scene.id}-${hash}.mp3`;
    await writeFile(new URL(file, publicDir), Buffer.from(body.audio_base64, 'base64'));
    manifest.scenes[scene.id] = {hash, file, durationSeconds: clipDuration(alignment), words: alignmentToWords(alignment)};
    await saveManifest(manifest);
    console.log(`voiced ${scene.id}: ${manifest.scenes[scene.id].durationSeconds.toFixed(1)} s`);
  }

  await saveManifest(manifest);
  const keep = new Set(Object.values(manifest.scenes).map((entry) => entry.file.split('/').pop()));
  for (const name of await readdir(voiceDir)) {
    if (name.endsWith('.mp3') && !keep.has(name)) await unlink(new URL(name, voiceDir));
  }
  console.log(stale.length > 0 ? `Voice cache updated (${stale.length} scene(s)).` : 'Voice cache already up to date.');
}

if (process.argv.includes('--check')) await check();
else await generate();
