# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Animated key-line captions and animated title cards:
  `render_captioned_clip` and `make_title_card` (word-by-word, warm grade,
  slow push-in), drawn with Pillow because many ffmpeg builds lack `drawtext`.
- `transcribe_media` `profile: "mixed"` and `words`, plus `transcribe_window`,
  for code-switched speech (Hindi + English) and long clips.
- `snap_cuts` (cut on pauses so sentences finish) and `find_silences`.
- `qa_export`: measured checks on the delivered file (decode, length, A/V
  sync, loudness, true peak) and a contact sheet of every join.
- Per-block `mute` and `clean_voice` in the edit plan.
- `xfade_dur` and any ffmpeg `xfade` name for transitions (calm pieces
  want `fadeblack`/`dissolve` at about 1 s).
- Skill: `references/field-notes.md` and `workflows/styles.md` (lessons from
  real edits), plus caption, privacy and mood questions in the questionnaires.
  Workprint-first and verify-the-delivered-file practices follow ideas from
  the open-source make-the-film skill; Smart Cut-style tightening was inspired
  by Klipeo's product page (ideas only, no code or text reused).

### Fixed
- Cut clips keep square pixels (`setsar=1`); a drifting SAR made `concat`
  refuse to join clips.
- Cards no longer crash on Windows/Linux: fonts resolve per platform and fall
  back to Pillow's built-in font.
- Music bed loops are crossfaded and end on a fade-out; `.m4a` names get AAC
  instead of failing on PCM.
- `validate-export` now measures the file instead of only checking size and
  resolution.

## [0.1.0] - Unreleased (first npm release)

### Added
- `itsdonebro` npm package: connect to Claude Code with
  `claude mcp add --scope user itsdonebro -- npx -y itsdonebro`.
- Self-installing local engine in `~/.itsdonebro/engine/<version>`, with
  `doctor` and `setup` commands.
- Bundled editing guide (`get_editing_guide`), so no separate skill install.
- Music license records: `fetch_music` requires a per-track license and writes
  `<file>.license.json`.
- `ITSDONEBRO_ENGINE_BIN` to use your own engine build (`FRAMEFLOW_BIN` is a
  deprecated alias).
- CI on macOS, Linux and Windows, including an end-to-end MCP test of the
  packed npm tarball.
- `get_token_usage` tool: estimated tokens each tool call added to the
  agent's context, per project (`logs/token_usage.jsonl`) and per session.
  The skill shares the summary at the end of every edit.
- Compatibility guide: supported systems, agents and first-run download sizes.
- Project governance: Apache-2.0 code license, CC BY 4.0 docs, security,
  privacy, usage and trademark policies.

### Changed
- `doctor` now catches a Python without `venv` (common on Debian/Ubuntu) and
  prints the install command; failed installs no longer print stack traces.
- Tool results are compact JSON (pretty-printing cost ~25% more tokens).
- Engine errors reach the agent as a one-line cause plus a short log tail.
- Path confinement also follows symlinks, so a link inside a project can't
  redirect writes outside it.
- Relicensed from MIT to Apache-2.0 before the first release.
- `fetch_music` and `build_music_bed` now write only inside the project
  (`assets/music/`).
- `render_final` no longer overwrites an existing export without
  `overwrite: true`.
- `fetch_music` identifies itself honestly (`itsdonebro-engine` user agent).
