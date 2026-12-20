# Style recipes

Pick from the brief; do not mix recipes in one video.

## Energetic tech vlog

- Pace: jump cuts, sentences complete, dead air trimmed (`find_silences`).
- Joins: `transition: fade`, `xfade_dur: 0.4`, or hard cuts inside a scene.
- Punch-ins: alternate 1.0x / 1.15x on talking heads for the excited beats.
- Music: upbeat bed, volume 0.35, ducking on (default release).
- Cards: chapter cards (time + activity), intro with vlog number and date.
- Captions: optional; hook line and punchlines only.

## Peaceful / heart-touching

- Pace: let a sentence land, hold the pause. Cut only on pauses
  (`snap_cuts`, min gap 0.6 s). Few sections, long holds.
- Joins: `transition: fadeblack` or `dissolve`, `xfade_dur: 0.8-1.2`.
- Picture: `render_captioned_clip` (warm grade, slow push-in).
- Captions: key lines only, word-by-word, 1-2 gold words per line.
- Music: soft piano or warm lo-fi, volume ~0.3, slow duck. Confirm the mood
  with the user; "peaceful" is often heard as "sad".
- Cards: one animated title (`make_title_card`), one quiet end card that
  carries the music credit.
- Length: 3-5 minutes from a long monologue is normal. Do not pad.
