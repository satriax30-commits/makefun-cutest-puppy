# Strategy — Draw the Cutest Puppy

## How the judge decides (in order)
1. Cuteness at first glance — the "aww" factor.
2. Craft — composition, colour, detail.
3. Originality — a fresh take, not a generic puppy picture.
4. Fit to the theme.

## The scene
Milo, a tiny cream puppy in a light-blue raincoat with yellow buttons,
leaps over a garden puddle in warm morning light. One front paw is raised
in a wave, the other splashes down into the puddle; a little yellow
butterfly sits on his nose. He has huge glossy eyes with lashes, floppy
ears (one flying up with the jump), a happy open mouth with his tongue
out, blush cheeks, and a red collar with a gold name tag reading "Milo".
The garden around him is soft and warm: sun, clouds, hedge, flowers,
grass, two more butterflies, sparkles.

## Why this scene
- **Puppy small + one oversized everyday object:** the puddle is drawn
  big and reflective, and the raincoat is oversized on the tiny puppy —
  the proven pattern from our best image entries (cutest-cat-picture
  #15/2491).
- **One small action:** the mid-jump splash, not a static pose. The
  raised paw + the splash droplets give motion and a story in one frame.
- **Warm light:** a peach morning sky with sun glow and sparkles makes
  the cream fur and blue coat pop without clashing.
- **Named puppy:** "Milo" on the collar tag adds charm and makes the
  puppy feel like a character, not a stock drawing. No explanatory text
  in the image — cuteness is shown, not explained.
- **Scene richness:** hedge, flowers, grass, clouds, butterflies and
  ripples fill the frame so the image reads as a full illustration, not
  a sparse portrait on a blank background.

## How it differs from our previous dog entry
Our earlier entry (cutest-dog-picture-showdown) was a golden puppy
sitting still in a woven basket wearing a red scarf, front-facing on a
plain cream background. This entry is a different puppy (cream, not
golden), a different setting (garden puddle, not a basket), a different
action (mid-jump splash, not sitting), a different outfit (light-blue
raincoat, not a red scarf), and a different composition (full garden
scene, not a plain background). Nothing is reused: new drawing code,
new layout, new palette.

## Build
`draw_puppy.py` (Python + Pillow, fixed seed, no network/clock) draws
the picture deterministically to `assets/entry.png` (1024x1024, under
1 MiB). `main.ts` (Node 22 stdlib only) validates the PNG (magic bytes,
IHDR 1024x1024, size gate) and writes a byte-identical copy to
`/output/entry.png`, then re-reads and re-validates the written file.
