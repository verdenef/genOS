export type Word = {text: string; start: number; end: number};
export type VoiceEntry = {hash: string; file: string; durationSeconds: number; words: Word[]};
export type Manifest = {voiceId: string | null; modelId: string | null; scenes: Record<string, VoiceEntry>};
export type Padding = {leadSeconds: number; tailSeconds: number};
export type SceneSlot = {id: string; from: number; durationInFrames: number};

/** A scene lasts its target length, or longer if its voice clip plus padding needs it. */
export function sceneFrames(targetSeconds: number, entry: VoiceEntry | undefined, fps: number, pad: Padding): number {
  const voiced = entry ? pad.leadSeconds + entry.durationSeconds + pad.tailSeconds : 0;
  return Math.ceil(Math.max(targetSeconds, voiced) * fps - 1e-6);
}

/** Scenes back to back, in order. */
export function layoutScenes(
  scenes: {id: string; targetSeconds: number}[],
  manifest: Manifest,
  fps: number,
  pad: Padding,
): SceneSlot[] {
  let from = 0;
  return scenes.map((scene) => {
    const durationInFrames = sceneFrames(scene.targetSeconds, manifest.scenes[scene.id], fps, pad);
    const slot = {id: scene.id, from, durationInFrames};
    from += durationInFrames;
    return slot;
  });
}
