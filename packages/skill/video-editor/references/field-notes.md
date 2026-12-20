# Field notes — lessons from real edits

Short, specific, learned the hard way on real vlogs (an 18-clip energetic tech
vlog and a calm midnight talk in Hinglish). Each line is something that went
wrong or right and what to do about it.

## Before cutting

- **Listen for private moments.** Brushing-teeth chatter, phone calls and
  family talk end up in raw footage. Scan transcripts for them and ask. Use
  `mute: true` on the block (keeps an audio stream so joins still work).
  Muting audio is not hiding the picture: ask whether a call or a screen
  should be on camera at all.
- **Ask what the key moment is.** "Show the office but not the call" got
  resolved wrongly twice. When the user's instruction can be read two ways,
  ask once, with the clip name and timestamp.
- **Transcribe code-switched speech with the `mixed` profile.** Hindi+English
  with the default profile (VAD on, context carried) dropped or translated the
  Hindi and looped phrases ("I keep the courage" x3). Use model `large-v3`,
  an explicit `language`, `profile: "mixed"`. Never caption from a transcript
  you have not spot-checked against a second pass.
- **Don't run the big model over a long clip when you only need a few
  passages.** Pick candidate windows from a cheap pass, then
  `transcribe_window` each one (CPU large-v3 ran ~6x slower than real time).
  Re-check any window that looks garbled; leave it out if it stays garbled.

## Cutting

- **Cut on pauses, not timestamps.** Run `snap_cuts` with word timings so a
  range starts a beat before the first word and ends a beat after the last.
  Users' top complaint on the first cut was sentences being chopped.
- **Don't trust a clip's duration as its worth.** A 13-minute monologue gave
  four minutes of usable material; most of the rest was repetition.
- `find_silences` lists dead air. It is a candidate list: in a reflective
  piece the pause is the emotion.
- After scaling, SAR can drift (e.g. 9328:9333) and `concat` refuses to join.
  The cutter now forces `setsar=1`; keep that if you write your own filters.

## Look

- Energetic vlog: jump cuts, 0.4 s `fade`, punch-ins, bright grade.
- Calm/heart-touching: `fadeblack` or `dissolve` at 0.8-1.2 s, long holds,
  slow push-in, natural warm grade, soft piano or lo-fi bed. See
  `workflows/styles.md`.
- A blue shadow tint plus heavy bloom turned cream walls lavender. Keep the
  grade subtle and judge it on bright walls and skin.
- ffmpeg builds often have no `drawtext`. Draw text with Pillow and overlay
  it (that is what `render_captioned_clip` and `make_title_card` do).
- Fonts: the user disliked a serif italic for subtitles. Default to a clean
  light sans, and ask for a font preference when text matters.

## Captions

- Caption **key lines only** (6-10 per few minutes), not everything. Pick the
  lines a viewer would repeat. Translate code-switched lines to the language
  the viewer reads, and offer the original script.
- Animate word by word, timed to the voice. Highlight 1-2 words per line.
- Emphasis matching ignores punctuation and case ("Courage," matches
  "courage"). Pass plain words.
- Show the chosen lines to the user and let them swap any before final.

## Music

- **Mood matters more than genre.** A "peaceful, heart-touching" brief still
  got "too sad" for a cello/choir piece. Offer 2-3 moods (warm, hopeful,
  reflective) and play-test before committing; say plainly that you cannot
  hear it yourself.
- **Licence per track, on the track's page.** CC BY is free, not
  "copyright-free": credit must be visible, and Content ID claims can still
  appear (keep the track's ISRC/licence for a dispute). Copy the
  `attribution_text` exactly into the end card and `YOUTUBE.txt`.
- Ask before every download; state filename, source and size.
- Loop short tracks with crossfades (the bed builder does), end on a fade.
  Duck under speech with a slow release (about 900 ms) for calm pieces.

## Rendering and delivery

- Render a **workprint first** (the whole timeline with sound, any quality),
  show it, then render the master. Don't build the final before the idea works.
- `overlay` against a looped still never ends: give it a length, set
  `eof_action=pass`, and always pass `-t`. An orphaned ffmpeg burned CPU for
  hours before it was noticed.
- Persist scripts and intermediates in the project, not a temp folder: a
  reboot wiped hours of work once.
- Use `qa_export` on the delivered file: decode check, length, A/V sync,
  loudness and peak, plus a contact sheet at every join. AAC can peak higher
  than the source it was encoded from, so measure the export.
- Say what you did not verify. If you did not listen to the mix, say so.
- Tell the user honest timing. "About 40 minutes" beats "almost ready".
