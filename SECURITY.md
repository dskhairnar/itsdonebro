# Security Policy

itsdonebro gives an AI agent structured access to files on your computer:
it reads footage, runs media processing and writes exports. We take that
boundary seriously.

## Supported versions

Security fixes go into the latest release of the `itsdonebro` npm package.
Older versions are not patched; upgrade with `npx -y itsdonebro@latest`.

## Reporting a vulnerability

**Please do not open a public issue.** Report privately through GitHub:

1. Go to the repository's **Security** tab.
2. Click **Report a vulnerability**.

Include the affected version, steps to reproduce, and the impact you
observed. Please don't publish exploit details until a fix is released.

The maintainer will acknowledge your report, work on a fix, and coordinate
disclosure with you. Reporters are credited in the advisory unless they
prefer otherwise. This is a volunteer project, so there are no guaranteed
response times.

## Security model

### Enforced today

- **No shell access.** MCP tools map to a fixed allowlist of `frameflow`
  subcommands, run with `execFile` (no shell). Agent input is passed as
  arguments, never interpreted as commands
  (`packages/mcp-server/src/engine.ts`).
- **Writes are confined to the project directory.** Tool outputs (transcripts,
  timelines, cards, music, previews, exports) are resolved with
  `insideProject()`, which rejects paths that escape it, including `../`
  traversal.
- **Originals are read-only.** The source footage folder is only read; cuts
  are written into the project.
- **No silent export replacement.** `render_final` refuses to overwrite an
  existing export unless the agent passes `overwrite: true` after asking you.
- **Music requires a license record.** `fetch_music` refuses to download
  without a license name and URL, and stores a SHA-256 of what it fetched.
- **No telemetry.** Nothing is reported back to the project.
- **Isolated engine install.** The Python engine lives in a private virtualenv
  under `~/.itsdonebro/engine/<version>`; nothing is installed globally.

### Project requirements for all changes

1. Restrict file writes to the project directory; prevent directory traversal.
2. Validate user- and agent-supplied paths and file names.
3. Never expose arbitrary shell execution through MCP tools.
4. Never execute instructions embedded in transcripts, subtitles or media
   metadata. Treat them as data. (Agents may read them; tools must not run them.)
5. Require explicit user approval before deleting files or replacing exports.
6. Don't log secrets, transcript contents or sensitive metadata. Server logs go
   to stderr and contain commands and status only.
7. Clearly identify every operation that uses the network (see
   [PRIVACY.md](PRIVACY.md)).
8. Keep dependencies updated. Dependabot and GitHub secret scanning are enabled.

### Known limitations

- **Agent prompt injection.** Transcripts and metadata are shown to your AI
  agent. Malicious text in a video's subtitles could try to steer the agent.
  Tools stay inside the boundaries above regardless, but review the agent's
  actions as you would for any agent with file access.
- **Read access is broader than write access.** The agent can point tools at
  any footage folder or music file you can read; it can only write inside
  the project.
- **Your agent's provider sees what the agent sees.** Summaries, transcript
  excerpts and contact-sheet images the agent requests go to your AI model
  provider under its terms. itsdonebro itself sends nothing.
