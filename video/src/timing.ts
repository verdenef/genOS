export type Word = {text: string; start: number; end: number};
export type SceneSlot = {id: string; from: number; durationInFrames: number};

/** Scenes back to back, in order, each lasting its target length rounded to the nearest frame. */
export function layoutScenes(scenes: {id: string; targetSeconds: number}[], fps: number): SceneSlot[] {
  let from = 0;
  return scenes.map((scene) => {
    const durationInFrames = Math.round(scene.targetSeconds * fps);
    const slot = {id: scene.id, from, durationInFrames};
    from += durationInFrames;
    return slot;
  });
}
