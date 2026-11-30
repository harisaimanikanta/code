---
name: voiceover-to-video
description: Turn a voiceover (mp3/wav) + its script into a finished vertical 1080x1920 Short, ALWAYS in a premium STYLIZED CARTOON 3D look (sculpted cartoon characters, satin SSS skin, real soft shadows, cinematic lighting; never photoreal, voxel, low-poly or flat 2D) - either a CINEMATIC 3D DOCUMENTARY in Blender (default for history/science/true stories - sequence-first storyboard gate, stylized cartoon cast on one rig, period sets, procedural PBR materials, per-shot motivated lighting, operated camera grammar, anatomical cutaways, designed transitions, word-synced reveals) or a polished 3D feature-animation cartoon style rendered with Three.js - sculpted characters with expressive emotional faces and lip-sync, cinematic mood lighting, densely dressed sets, one continuous camera take, portal transitions on the narrator's pauses, word-synced captions, a polished storyboard sheet for approval (or faithful following of the user's storyboard), automated QA and a self-improving lessons memory. Use when the user gives a voiceover/audio (optionally with script text) and wants the video made.
argument-hint: "<voice.mp3> [script.txt]"
---

# Voiceover → Video

Skill folder: `${CLAUDE_SKILL_DIR}`.

## CRITICAL VISUAL STYLE: stylized cartoon 3D (applies to every mode, every video)
The output is ALWAYS a professionally art-directed, premium **stylized cartoon 3D** film: appealing sculpted cartoon characters
with smooth geometry, large expressive eyes, real fingers and designed clothing; subtle satin SSS skin (controlled highlights on the
forehead, nose, cheeks and chin, never flat, never oily); physically convincing soft shadows (contact shadows, AO, self-shadowing);
smooth detailed cartoon sets with real material separation and depth; large soft key + fill + rim + bounce lighting; and
clean Cycles rendering (20+ spp, denoised, deep focus). **v7 (lesson L071, user feedback): NO grain, NO fog/haze glow, NO film
grain or sepia in post, NO razor-thin focus, NO shots whose subject is a blurred back of a head or a macro of nothing.** Bodies are
SDF-sculpted (`sdfbody.py`): soft shoulders/elbows, chunky 4-finger hands that start inside the cuff (never detached).

**Explainer clarity (L071):** a 3D cartoon Short must *explain* the voiceover. Before storyboarding, study 3-6 reference explainer
Shorts (YouTube storyboard sprites: `yt-dlp --extractor-args youtube:player_client=mweb -f sb0 --write-thumbnail URL`, then tile the
frames). Then every line gets (1) a clear medium shot of WHO does WHAT, (2) an on-screen graphic from `scripts/gfx.py`: name tags,
labels with pointers on the object, rings on the key detail, stamps (NO!), speech bubbles, year titles/counters and measuring
brackets, tracked to 3D anchors exported by `film.py --anchors`. Spec them in the production's `gfx_spec.py`; post composites them
under the captions. Preview the graphics over the stills contact sheet before the full render.
**Never:** photoreal humans or skin, live-action looks, Minecraft or voxel worlds, low-poly primitives, flat 2D or cel/outline
shading, a cheap plastic-toy look, oversized body parts, or mixed styles in one film.
**Characters (L073):** read `references/character-reference-study.md` (study of 354 Pixar / Blender Studio / CGMeetup / Zack D.
videos: big bulb noses, chunky brows, lidded eyes, sculpted hair locks, 5-finger hands, open coats, chunky hero props);
`scripts/study_refs.sh` repeats the study.
**Read `references/cartoon-3d-style.md` before every production** (style sheet, skin shader, lighting rig, consistency gate).
In Blender the kit already defaults to it: `human.STYLE = TOON` (`set_style('realistic')` is for anatomy references only and never
shares a frame with toon characters). Run `python3 ${CLAUDE_SKILL_DIR}/scripts/toon_lookdev.py --out <dir>` (portrait/medium/full
sheet) after any character change and before every full render. Worked example: `productions/forssmann-toon/` in the repo
(the v5 Forssmann storyboard, re-cast in the toon style).

**Default style: polished 3D feature-animation cartoon** (not brutalist). Rounded, sculpted characters with expressive faces
(glossy eyes with irises and lids, brows, lips, teeth, 14 emotions, lip-sync). Warm cinematic mood lighting with a key, rim, practical
lights and haze. Densely dressed rounded sets. Reference: `example/cartoon/` (scene.js, TREATMENT.md, storyboard sheet, demo.mp4).
Full production reference: `example/dna-case/` (104 s true-crime explainer: 11 sets incl. study, 70s street, bedroom, offices, DNA world, records
room, family tree, suburb, lab, arrest; host lip-sync, portal map, emotion tracks; sets.js has cars, police props, filing cabinets, portraits…).
**Realism reference:** `references/reference-look.md`, a frame-by-frame breakdown of the user's reference reel (low-key practical
lighting, soft contact shadows plus AO, glossy hero reflector, long lens plus bokeh, cut-based clarity). Read it before lighting a set.
Build with `kit/look.js` (mood, faceRig, soft materials), `kit/toon.js` (cast), `kit/props.js` (cozyRoom/lab/street + props). Worked example (87.7 s, 22 environments): `example/` (scene.js + sets*.js + TREATMENT-v2.md + voiceover.mp3).
Kit API and gotchas: `references/kit-api.md` (+ `kit/fx.js` particles/beams/camera helpers, `kit/toon.js` cartoon cast with `reach()` IK).

## Cinematic documentary mode (v5, default for history / science / true-story narration)
Use it whenever the story is real (history, medicine, science, true crime) or the user asks for "cinematic", "documentary", "realistic"
or "Blender". It replaces the "sentence -> object" habit with film-making: a director's storyboard, art-directed sets, motivated light,
an operated camera and designed transitions. **Read `references/cinematic-standards.md` first** (diagnosis of why v1-v4 looked generic,
lighting recipes, camera grammar, asset/material standards, render budget, QC). Worked example: `example/forssmann-cinematic/`
(storyboard.json, film.py, textures.py, post.py, render_all.sh).

Kit (`blender/cinema/`, Blender 5.x Python; in a container `pip install bpy==5.3.0` works when blender.org is blocked):
`ck.py` (render/colour, procedural PBR library, bevelled/lathe/tube modelling, lights incl. three_point/practical/window/haze, `Shot`
camera bound to cut markers with eased dolly/track/orbit/crane/rack-focus moves), `human.py` (stylized cartoon cast by default (STYLE=TOON: 6-head proportions, big eyes with lash lines, button nose, crisp mouth, satin SSS skin, chunky fingered hands); realistic proportions only via set_style('realistic'): garments as
silhouettes on one rig, sculpted head + expressions, real eyes with lids, fingers, IK with hold/ramp keys, walk/sit/look/talk/breathe),
`anatomy.py` (ghost figure with skin dissolve, cutaway skeleton, sculpted heart + vessels + beat, venous road, catheter growth,
road glow, X-ray mode), `props29.py` (1920s rooms with real openings, windows, doors, hospital furniture, surgical lamp, operating table,
instrument cabinet, X-ray apparatus + light box, desks, books, amphitheatre, stage, modern cath lab).

Stages (each is a gate; do not skip):
1. **Analyse** - `learn.py brief`; `align.py voice.mp3 script.txt align/` (strip ElevenLabs [tags]; spell numbers); read pauses + tags.
2. **Storyboard** - write `storyboard.json` (sequences with takeaways; shots with the 10 fields, camera type, lighting setup,
   transition, word-synced action, continuity block). Gate: `scripts/shotlist_check.py storyboard.json align/words.json` -> `STORYBOARD OK`.
3. **Prepass** - render any texture that must match the 3D (radiographs, charts) from the same models; generate 2D props with PIL
   (accurate or unreadable text only).
4. **Build** - `film.py --set NAME` per set (one set per process, lesson L043). Stills of every shot (`--stills 1A,2B@0.9,...`) at
   360x640 -> contact sheet (`scripts/contact_sheet.py`) -> fix (generic assets, flat/blown/black frames, camera inside geometry,
   tangled poses, unreadable action, empty frames) until every panel tells its takeaway. Show the sheet as the storyboard approval.
5. **Render** - `render_all.sh` (resumable). CPU budget: 540x960, 8 spp + OIDN, `--step 2`; GPU: 1080x1920 every frame.
6. **Post** - `post.py`: per-shot motion interpolation (never across a cut), per-shot grade (memory sepia, light transitions, fades),
   upscale + sharpen + grain, captions/supers (ASS), voice over a ducked sound bed, loudnorm -14 LUFS.
7. **QC + learning** - `scripts/review.py final.mp4 <workdir>`, look at the sheet, `learn.py add/run`, fix the kit, commit `learning/`.

## Renderer choice (v4)
- **Blender (preferred for quality):** `blender/bkit.py` builds rigged cute characters (IK hands with world-space targets, face rig with
  emotions, blinks and lip-sync, mitten hands), the two approved looks (`look_night`: warm lamp key, cool window rim, city bokeh;
  `look_day`: one strong side sunbeam with cast shadows, saturated palette), props and **shots with clean cuts** (`shot()` binds cameras to
  timeline markers). Reference production: `example/dna-case-blender/` (dna.py, textures.py, post.py for titles and captions, render_all.py).
  Build **one set per Blender run** (`--set NAME`): only the active scene animates correctly in background mode. Render stills here with
  Cycles CPU for the storyboard (about 4 s each at 360×640). Render the final video on the user's GPU (EEVEE, about 1–3 s per frame) with
  `render_all.py`, see README-LAPTOP.md, or directly when a computer folder is connected.
- **Three.js (fallback, no GPU needed):** the kit below. It can't do ray-traced reflections; use it when Blender isn't available.

## Setup (ask first, once)
`bash ${CLAUDE_SKILL_DIR}/scripts/setup.sh` (npm deps, pocketsphinx, ffmpeg check, Playwright Chromium).

## Learning loop (every production, no exceptions)
This skill gets better with every video. Its memory is `learning/` (lessons.json = every mistake ever made, with cause, fix and rule;
runs.jsonl = scorecard of every past video; bar.json = the quality floor, which only goes up).
- **Before anything:** `python3 ${CLAUDE_SKILL_DIR}/scripts/learn.py brief`. Read it fully. Its "MUST APPLY" rules outrank habits and the
  example; its "weakest areas last time" get your effort first.
- **Before the full render:** `TREATMENT.md` ends with `## Lessons applied`: one line per must-apply lesson ID saying how this production
  avoids it. `learn.py gate <workdir>` must print `GATE OK`.
- **After the render (post-mortem):**
  1. `python3 ${CLAUDE_SKILL_DIR}/scripts/review.py final.mp4 <workdir> --portals "<t:w,...>"` measures every second
     (dark/blown/flat/grey/empty/soft frames, frozen camera, hard cuts, monotony) and writes `review/sheet.png`. Look at the sheet and the flag frames.
  2. Be a harsh critic: compare with the previous run and with a broadcast-quality animated Short. Every problem you or the review find:
     `learn.py add --area … --title … --symptom … --cause … --fix … --rule …` (a repeat bumps the old lesson automatically; repeats must be
     fixed in code: kit default, template, or a review.py check, then `learn.py promote ID --where …`).
  3. Anything the user says about the result is a lesson with `--source user`, recorded verbatim in spirit, and outranks your own opinion.
  4. `learn.py run --project <name> --review <workdir>/review/review.json --score story=N storyboard=N camera=N transitions=N composition=N
     lighting=N materials=N sets=N character=N motion=N captions=N polish=N --next "…" [--feedback "user words"] [--approved]`.
     Anything BELOW BAR is fixed and re-rendered (affected range) before delivery. `--approved` only when the user accepts it; that raises the bar.
  5. Fix the skill itself, not just this video: when a fix is reusable, put it in `kit/`, `example/` or the scripts.
  6. **Persist:** the memory only survives if it is saved. Commit `learning/` (+ any kit fixes) in the skill's git repo and push
     (ask the user once per session). In a cloud session the container is discarded, so an unpushed lesson is a lost lesson.

## Workflow
0. **Memory first:** `learn.py brief` (above).
1. **Get the script text.** If the user gave a script, use it (keep stage tags like `[PAUSE]` - align.py strips them). If they gave only audio,
   transcribe it yourself: `python3 ${CLAUDE_SKILL_DIR}/scripts/transcribe.py voice.mp3 <workdir>` (offline Whisper; pip install sherpa-onnx).
   It writes `script.txt` with numbers spelled out for the aligner, plus `numbers.json` for restoring digits in captions. Fix names by hand.
   Ask for the script only if transcription is impossible.
2. **Analyse the voice:** `python3 ${CLAUDE_SKILL_DIR}/scripts/align.py voice.mp3 script.txt <workdir>` → `words.json`, `lines.json`, `beats.json`
   (pauses > 0.3 s = transition slots; accents = stressed words). Read the output twice before designing.
3. **Story clarity first (lesson L031, the most important rule):** the viewer must understand the story from the pictures. Plan
   chapters (hook, setup, problem, turn, investigation, reveal, payoff). Every beat **literally shows the subject of its sentence**
   (who/what/where), one idea per shot, held at least 2.5 s. Put the key fact on screen as a title: export `titles = [{t0, t1, text, sub}]`
   (big pill at the top, e.g. "13 VICTIMS", "1986", "MATCH"). Explain mechanisms with a clear diagram or chart in the world (a screen, a board),
   not with metaphors. Keep recurring anchors (same characters, same room for a whole chapter). Use fewer environments and gentle camera moves;
   portals only at chapter breaks. **Mute test:** with the audio off, the storyboard panels alone must tell the story.
4. **Treatment** (`<workdir>/TREATMENT.md`, same table format as `example/TREATMENT-v2.md`): for every line → what we SEE (literal + creative
   metaphor), camera move, and the portal used at the next pause (window, lens, door gap, liquid, mouth, screen, paper, gold, gas…).
   Show it to the user and wait for approval when they asked to review; otherwise continue.
5. **Build `<workdir>/scene.js`** from `example/cartoon/scene.js` (look + cast + acting); for multi-environment portal structure, borrow from `example/scene.js`: copy needed sets from `example/sets*.js`, keep its structure
   (SEG list of environments, PORTALS = [time, halfWidth, fillColour, zoom] at pauses, ACCENTS = stressed-word times, captions from `lines.json`).
6. **Storyboard sheet (approval gate):** `python3 ${CLAUDE_SKILL_DIR}/scripts/storyboard.py scene.js <workdir> --title "…"` renders
   one real frame per treatment row and lays out a polished sheet (numbered panels, timecodes, camera, narration, what we see,
   transitions). Look at every panel first and fix weak ones. Then show it to the user and wait for approval before the full render.
   **Following a user's storyboard:** `python3 ${CLAUDE_SKILL_DIR}/scripts/split-storyboard.py board.png --out <workdir>/board` → look at every panel;
   write `<workdir>/storyboard-follow.md` (panel → beat time, framing/angle, subject and pose, emotion, props, palette from board.json);
   make the treatment follow it panel by panel. Then render our sheet with the same numbering and compare side by side. Every panel must match in composition,
   subject, emotion and colour, rebuilt in our polished 3D cartoon style (not traced).
7. **Stills check:** `node ${CLAUDE_SKILL_DIR}/scripts/render.mjs scene.js --preview --still t1 --still t2 …` (one per segment). View them; fix framing.
8. **QA:** `node …/render.mjs scene.js --width 270 --height 480 --qa 0.25 --qa-ignore "<portal t:w,…>"` must print `QA OK`.
9. **Gate + render:** `learn.py gate <workdir>` → `bash ${CLAUDE_SKILL_DIR}/scripts/render-chunks.sh scene.js voice.mp3 final.mp4`
   (resumable 10 s chunks at 720×1280, ~1.6 s/frame on CPU, run in the background; concatenates, upscales to 1080×1920, muxes the voice, yuv420p).
10. **Post-mortem** (Learning loop above), fix anything below bar, then deliver with the scorecard and what improved since the last run.

## Rules (learned the hard way; the live list is `learn.py brief`)
- **One take, zero cuts; the camera never stops** (always a move + `drift()`); scene switches only inside a portal fill at a pause.
- **No glow by default:** `makePost(..., { bloom: 0 })`, no `glowMat`/`halo`/emissive boosts unless the user asks. Keep exposure ~0.8–0.9 on white sets.
- **Props via IK:** place the prop where it must be, then `toon.reach(side, gripPoint)`. Never hand-tune arm angles. Check poses from 3+ angles.
- **No dead space:** foreground props, busy set dressing, particles (dust, bubbles, sparks, gas, pages).
- **Camera safety:** write camera moves with `shots([{t,pos,at,fov}…])` (kit/fx.js: no snaps), pass the position through `guardCamera()`, and call
  `lensProbe(scene, cam)` every frame: QA (`--qa`) then reports any frame where the lens touches a prop, door or wall. Portals fill the frame
  before the lens reaches the object. Characters walk around furniture and cars, never through them.
- **Gestures:** every hand move uses `env(t, start, end, fade)` ramps (fade >= 0.3 s) and blends from the rest pose; props are held from the start
  (never fly in from across the room); IK elbows follow the character's own frame.
- Saturated grade (sat ~1.25, con ~1.08) is on by default; captions 1–3 words from `lines.json`.
- Stylized cartoon 3D only (see the CRITICAL VISUAL STYLE section): cartoon characters, never photoreal humans, voxels, low-poly or flat 2D.
- **Acting (lesson L035):** normal people act subtly (`makeToon({acting: 0.4-0.55})`, mostly calm/thinking/worried); villains look evil by *design*
  (hood, dark mask, `catchlights: false`, `menacing`, red rim + `faceRig({keyY: -0.35})` under-light), never by grimaces. Every line has an emotion (`toon.face`) that changes on the meaning, lip-sync (`speech`) while a character talks, matching `posture`,
  eyes on what matters, hands busy (`reach`/`grip`). Faces are the story: hold medium close-ups on emotional beats, with the head in the upper third and headroom.
- **Look:** `mood()` + `faceRig()` on every set, all materials via `soft()`, sets dressed with `props.js` (foreground, midground and background), dust in light beams.
- Walks use `toon.walkDist(metresTravelled)` so feet never slide.
- **9:16 is narrow:** at 2.3 m the frame is only ~0.9 m wide. Keep a two-shot within 0.35 × camera distance, put characters facing the camera
  (behind desks, not in front of them), and never route a camera move through anyone (render the midpoints).
- **Real people and crimes:** imply violence (shadows, props, reactions) and never show it. Real people are generic cartoons, not likenesses.
