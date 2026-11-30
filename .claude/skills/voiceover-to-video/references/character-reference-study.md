# Character reference study (v7): what premium 3D cartoon characters do

Studied on 2026-11-30: 354 videos (thumbnails and storyboard sprites) from Zack D. Films (3D explainer Shorts), Pixar
(features, SparkShorts, scene breakdowns), Blender Studio (Sprite Fright, Charge, Coffee Run, facial-rig course),
CGMeetup and TheCGBros (ESMA, Gobelins and studio shorts), Lucas the Spider, Oddbods, Pocoyo, and 3D history explainers.
Re-run the study with `scripts/study_refs.sh` (channel list -> thumbnails -> contact sheets) whenever the style is in doubt.

## Faces (the acting lives here)
- **Eyes** are big and set mid-face, with a large dark iris (brown/blue), a bright catchlight and a sculpted **upper lid
  that covers the top of the iris** (relaxed look). A thick dark lash line rides the lid edge. The lower lid is a soft shelf.
- **Brows** are thick, sculpted, darker than the hair, and tilt strongly: they carry most of the emotion at a medium shot.
- **Nose** is the most prominent form: a big round bulb on a soft bridge with nostril wings. It catches the key light and
  separates the face planes. Small "button" noses read as blank.
- **Mouth** is wide and shaped by sculpture (upper/lower lip masses, a carved line, tucked corners), not by lip colour.
- **Cheeks** are full apples with warm SSS (red in the ears, nose and cheeks). **Chin** is defined. Ears are generous.
- Neck is slender and clearly narrower than the head. Head-to-body: kids about 3.5 heads, adults 5-6 heads.

## Hair
- Sculpted **chunky locks** with a strong silhouette (fringe sweeping across the forehead, clumps over the ears, a
  crown with volume). Never a smooth cap. The hairline is soft and the locks overlap.

## Hands
- Human characters keep **five long, tapering fingers** with knuckles (four-finger hands are for creatures and toys).
- Hands read **large** (about the face height), slender, posed with intent (gripping props, pointing, gesturing).
- The wrist flows out of the sleeve; there is never a gap.

## Bodies and clothing
- Strong shape language per character (round, square, tall-thin), slim limbs, broad simple masses.
- Clothing has layers and accessories: collars, open coats over trousers, rolled sleeves, buttons, pockets, earrings,
  scrunchies, watches. A coat is OPEN at the front (trousers show) so it never reads as a dress.

## Props and environments
- Props are chunky, slightly exaggerated, bevelled and colourful, with wear (chipped enamel, scuffed wood) and clear
  silhouettes. Hero props are larger than life so they read at 9:16.
- Environments are dressed in three depths, lit warmly with practicals and daylight, never fogged out.

## Explainer specifics (Zack D. Films and 3D history explainers)
- Bright even light, everything in focus, one idea per shot, the object the narrator names in close-up, plus on-screen
  numbers/arrows/labels (see `scripts/gfx.py`).

## Implementation in the kit
- `sdfbody.head_prims()` (cranium, face mass, jaw, cheeks, brow ridge, bulb nose, lips, carved mouth line, chin, sockets),
  `human._hair_sdf()` (scalp shell from the head's distance field + combed locks), `sdfbody.hand_prims()` (5 fingers with
  knuckles), `_grow_body_sdf()` (open coat, separate sleeves/legs).
