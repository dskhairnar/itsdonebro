# Stage notes — when SKILL.md needs more detail

## Watching footage without eyes

Contact sheets tile ~12 frames per clip. Read them like a storyboard:
note location, who's on camera, whether it's talking-head or b-roll,
lighting, orientation. The `raw_*.jpg` is pixel-truth — if the sheet looks
upside-down but the tag says 0, trust the sheet and set `flip: true`.

## Choosing ranges

Work from transcripts, not vibes. A good talking range starts ~0.5 s before
speech and ends ~0.5 s after the last word. B-roll ranges are 5-15 s.
Keep retakes: last take wins. Dead air between sentences inside a range is
fine — it breathes.

## Ordering

Chronological is the default for day-in-the-life. Reorder only when the
brief says so or when a late clip answers an early question.

## Music

One continuous bed is the vlog standard; per-scene tracks only if the user
asks for mood shifts. Ducking (sidechaincompress) is on by default — the
bed sits at ~35% and drops under speech automatically.

## Fixing a first cut that "isn't understandable"

Usually sentences chopped mid-word or too many near-duplicate takes. Re-cut
with `snap_cuts`, keep the last take, and drop clips the user named. Then
re-check the length target: cuts shorten the video.
