# Showcase

## Purpose
Shows a new user, in about 126 seconds, what genOS does across its full stack (brownfield digest, kickoff, specialist personas, offline AST topology, Ponytail restraint, tiered SDD/batch + QA loop, shutdown Sanity Gate, cross-agent handoff, shielded updates, and 7 stack profiles), as a code-rendered video that the README links to ([[30_DECISIONS|DEC-021]], audio per [[30_DECISIONS|DEC-022]]).

## Status
`stable`

## Responsibilities
- Render the genOS showcase video (`out/genos.mp4`, 1920×1080, 30 fps, 90–130 s) and the README thumbnail from code.
- Derive dialogue blips and beat effects from committed source sounds; type one short dialogue line per scene in a text box, blipping while it types.

## Dependencies
- [[Kernel]]: The video depicts the kickoff and shutdown protocols, the brain files, and the install command; it must match them.

## Runtime References
- `video/`: Remotion project (scenes, components, sound-effect generator, render scripts).
- `video/src/script.ts`: Only home of on-screen dialogue text, scene lengths, and beat cues.
- `video/assets/sfx/type-blip.wav`: Human's own blip source (from their game project).
- `video/public/sfx/`: Committed generated blips and beat effects (`npm run sfx -- --check`).
- `video/thumbnail.png`: README hero image.
- Spec: `docs/superpowers/specs/2026-12-14-genos-showcase-video-design.md`.

## Invariants
- `video/src/script.ts` is the only home of the dialogue text; nothing else restates it.
- `video/` never ships in the genOS sdist or wheel; no kernel file references it.
- The MP4 and music are never committed; a clean checkout renders with no API key and no human-supplied sound effects.
- When the kickoff or shutdown flow, the brain file names, or the install command change, re-check `script.ts` and the scenes, then re-render.

## Notes
- The "any agent" claim must stay worded as "any agent that can read your repo": genOS needs file access, so a web chat without it does not qualify.
- Tool windows are generic frames with a text title; they never reproduce a product's interface or logo.

## Future Changes
- A 9:16 Shorts cut is out of scope for M7.
