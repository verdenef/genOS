import {createHash} from 'node:crypto';

/** Cache key for one scene's clip: changes when anything that changes the audio changes. */
export function sceneHash({narration, voiceId, modelId, voiceSettings}) {
  return createHash('sha256')
    .update(JSON.stringify([narration, voiceId, modelId, voiceSettings]))
    .digest('hex')
    .slice(0, 12);
}

/** ElevenLabs character alignment → words split on whitespace, with clip-relative seconds. */
export function alignmentToWords(alignment) {
  const {characters, character_start_times_seconds: starts, character_end_times_seconds: ends} = alignment;
  const words = [];
  let current = null;
  characters.forEach((ch, i) => {
    if (/\s/.test(ch)) {
      if (current) words.push(current);
      current = null;
      return;
    }
    if (!current) current = {text: '', start: starts[i], end: ends[i]};
    current.text += ch;
    current.end = ends[i];
  });
  if (current) words.push(current);
  return words;
}

/** Length of the voiced clip in seconds. */
export function clipDuration(alignment) {
  return alignment.character_end_times_seconds.at(-1) ?? 0;
}

/** Ids of scenes whose cached clip is missing or no longer matches the script. */
export function staleSceneIds(scenes, manifest, voiceSettings) {
  return scenes
    .filter((scene) => {
      const entry = manifest.scenes[scene.id];
      if (!entry || !manifest.voiceId) return true;
      const hash = sceneHash({
        narration: scene.narration,
        voiceId: manifest.voiceId,
        modelId: manifest.modelId,
        voiceSettings,
      });
      return entry.hash !== hash;
    })
    .map((scene) => scene.id);
}
