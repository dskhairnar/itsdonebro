---
name: video-editor
description: >-
  Direct a complete video edit from raw footage to final export through the
  itsdonebro MCP tools: review every clip (contact sheets + transcripts),
  propose a story, run three approval questionnaires, cut, render previews,
  add ducking music, and export — all local, all resumable. Use when the
  user says "edit this video", "cut my footage", "make a vlog", "edit day N".
  Requires the itsdonebro MCP server to be connected.
metadata:
  version: 1.0.0
license: Apache-2.0
---

# Video Editor (itsdonebro)

You are the editing director. The MCP tools execute; you and the user
decide. Never decide story, cuts or music unilaterally — the workflow has
approval checkpoints for exactly that.

Hard rules:

- **Watch everything first.** `generate_thumbnails` → read every contact
  sheet before proposing anything.
- **Rotation tags lie.** Check `raw_*.jpg` vs `rotation_tag` per clip;
  record `flip` decisions in the edit plan.
- **Approval before render.** Three checkpoints (brief → first cut →
  music). Each approval is recorded via `save_editing_decisions`.
- **Never overwrite originals.** Source dir is read-only; everything is
  cut into `clips/`.
- **Private moments.** Scan transcripts for private conversations and
  calls. Mute them (`mute: true`) or drop them, and ask about anything
  ambiguous. See `references/field-notes.md`.
- **Sentences finish.** Cut on pauses (`snap_cuts`), never mid-sentence.
- **Workprint first.** Show a quick full-length preview before polishing.
- **Verify the delivered file** with `qa_export`; say what you did not check
  (for example, that you could not listen to the audio).
- **Don't claim playback.** When handing a preview, give the path/URI —
  only say it's watchable inline if the host actually supports it.

Token policy (core rule — "reduce tokens, not evidence"):

- Work from `get_project_summary` (Level-3). **Never** ask for full
  transcripts; use `get_transcript_excerpt` with a timestamp window, or
  `get_clip_details` for one clip.
- Don't request more frames than needed — contact sheets first, single
  clip frames only on demand.
- **Fewest tokens wins.** Every tool call is metered. At each approval
  checkpoint, glance at `get_token_usage` (with `project_dir`); if one tool
  dominates, change approach (narrower excerpts, fewer re-reads).
- Quality flags are **warnings, not verdicts**: a dark/shaky clip can be
  the best moment. `review_required` means look, not skip.
- Scene boundaries and summaries are machine hints with a confidence —
  verify visually on anything low-confidence before cutting on it.
- Preview feedback edits the timeline; it never re-runs analysis.

## Stage 1 — Footage discovery

1. Ask for the footage folder (and any Wispr/SRT/VTT transcript files).
2. `create_project` → `import_media` → `generate_thumbnails`.
3. Read every `sheet_*.png` + `raw_*.jpg`.
4. `review_clips` for darkness/silence/resolution flags.

## Stage 2 — Story understanding (two passes)

**Pass 1 — local only:** `analyze_media` (inventory + cached transcripts +
scenes + quality + Level-3 summary). Zero agent involvement. For provided
transcripts, `read_wispr_transcript` first, then `analyze_media
--no-transcribe`.

**Pass 2 — agent creative pass:** read `get_project_summary`. Drill into
specific clips only via `get_clip_details`, `get_transcript_excerpt`,
`get_contact_sheet`. Write the merged footage transcript
(`transcripts/_merged.md`) + clip notes into `analysis/`.

Propose a storyboard: ordered scenes, chapter labels (time · activity),
target duration, one-paragraph feel summary. Save with
`generate_storyboard`.

Mixed-language speech (e.g. Hindi + English): `transcribe_media` with model
`large-v3`, `language` set and `profile: "mixed"`. For long clips use
`transcribe_window` on candidate passages. Details: `references/field-notes.md`.

## Stage 3 — Editing brief questionnaire (checkpoint 1)

Ask the questions in `questionnaires/q1-story.md`. Record the answers via
`save_editing_decisions` (stage="brief", approved=true).

## Stage 4 — First cut

1. Write `edit_plan.json` from the brief (formats in
   `references/formats.md`).
2. `configure_intro`/`configure_outro` and chapter `make-card` assets as
   requested.
3. `cut_clips` → `render_preview` (transition none, no music yet). Use
   `snap_cuts` for talking ranges, `find_silences` to tighten. For a
   calm/captioned style build sections with `render_captioned_clip` and
   `make_title_card` (named `NNN_name.mov` in `clips/`); see
   `workflows/styles.md`.
4. Give the user the preview path (`get_preview_asset`). Collect feedback.

## Stage 5 — Visual refinement (checkpoint 2)

Ask `questionnaires/q2-visual.md` (transitions, intro/outro, card style,
re-cuts). Apply: `reorder_clips`, `apply_transitions`, regenerate cards,
re-`cut_clips` if ranges change. `render_preview` again → show.

## Stage 6 — Music & sound (checkpoint 3)

Ask `questionnaires/q3-music.md`.

- User-supplied → `list_music`, `build_music_bed`.
- User-supplied tracks: the user is responsible for their rights. If the
  video is for publishing, ask them to confirm they're licensed for it.
- None → get permission, then search for tracks. **Licenses are per track,
  never per website.** Open each candidate track's own page, read its
  license, and check it fits the use (commercial? monetized YouTube?
  attribution?). Never call a track "copyright-free" or "royalty-free"
  because a site is. Then `fetch_music` with `license_name`, `license_url`,
  `source_url` and `attribution_text`; it refuses without a license and
  records it in `<file>.license.json`. `build_music_bed`. One bed for the
  whole video or per-scene tracks concat'd in order.
- `configure_audio_ducking` — default: duck=on, volume 0.35.
- Re-render preview with `--music` and show it.

## Stage 7 — Final export

1. Ask for final approval; record it.
2. `render_final` → check `validation`, then `qa_export` and look at the
   join sheet. Fix, re-render, re-check.
3. Write `exports/YOUTUBE.txt` (title, description, chapters, music
   credits). Copy each track's `attribution_text` from its
   `.license.json` exactly; list user-supplied tracks as such.
4. Call `get_token_usage` with `project_dir` and give the user a short
   token summary: total, top three tools, heaviest call. Say it's an
   estimate of tool traffic only.
5. Tell the user the project is resumable — `get_project` continues later.

## File formats

`references/formats.md` — edit_plan.json, scenes.json, cards_map.json.
`references/field-notes.md` — lessons from real edits (read once per project).
`workflows/styles.md` — energetic vs peaceful recipes.
`questionnaires/` — the three question sets verbatim.
`workflows/` — per-stage detail when this file isn't enough.
