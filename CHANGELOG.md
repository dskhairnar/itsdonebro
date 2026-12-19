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
