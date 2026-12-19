# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - Unreleased (first npm release)

### Added
- `itsdonebro` npm package: connect to Claude Code with
  `claude mcp add --scope user itsdonebro -- npx -y itsdonebro`.
- Self-installing local engine in `~/.itsdonebro/engine/<version>`, with
  `doctor` and `setup` commands.
- Bundled editing guide (`get_editing_guide`), so no separate skill install.
- Music license records: `fetch_music` requires a per-track license and writes
  `<file>.license.json`.
- Project governance: Apache-2.0 code license, CC BY 4.0 docs, security,
  privacy, usage and trademark policies.

### Changed
- Relicensed from MIT to Apache-2.0 before the first release.
- `fetch_music` and `build_music_bed` now write only inside the project
  (`assets/music/`).
- `render_final` no longer overwrites an existing export without
  `overwrite: true`.
- `fetch_music` identifies itself honestly (`itsdonebro-frameflow` user agent).
