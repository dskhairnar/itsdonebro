# Contributing to itsdonebro

We welcome contributions from developers, video editors, AI enthusiasts and
open-source contributors. By participating you agree to follow the
[Code of Conduct](CODE_OF_CONDUCT.md).

## 1. Before contributing

- Check existing issues before opening a new one.
- Discuss large architectural changes in an issue before implementing them.
- Follow the existing project structure (see [README](README.md#repo-layout)).
- Keep contributions focused and maintainable.

## 2. Development rules

These protect the project's core promise: your footage stays on your machine.

- Preserve the local-first architecture. Video processing belongs in the
  local engine (`engine/python`), never in a hosted service.
- Never upload user footage, transcripts or project files without the user's
  explicit, informed consent, and clearly disclose any feature that does.
- No telemetry, analytics or "phone home" behaviour.
- Keep MCP tools focused and structured. Don't send whole transcripts or
  unnecessary media data to agents; return summaries and let the agent drill in.
- Never modify or delete original footage. Write only inside the project
  directory.
- Keep processing resumable and caches reusable.
- Never execute arbitrary shell commands, and never build commands from
  untrusted input (agent arguments, transcripts, media metadata). Add new
  engine operations as fixed `frameflow` subcommands on the allowlist in
  `packages/mcp-server/src/engine.ts`.
- Validate filesystem paths and confine writes to the project directory with
  `insideProject()`.
- Music and other third-party media must carry a per-item license record
  (see `fetch_music`); never assume a whole website's content is free to use.

## 3. Code quality

- Include tests for new functionality (`tests/integration` for the engine).
- Follow existing formatting and type conventions (`tsc --noEmit` must pass).
- Document public APIs and MCP tools: the tool `description` is what agents read.
- Handle errors explicitly, with messages that tell the agent or user what to do.
- Avoid unnecessary dependencies. Any new dependency needs a license compatible
  with Apache-2.0 and an entry in [DEPENDENCIES.md](DEPENDENCIES.md).
- Update documentation when behaviour changes.

Local checks before opening a PR:

```bash
pnpm install && pnpm build
pnpm --filter itsdonebro lint
cd engine/python && pip install -e '.[dev]' && pytest ../../tests/integration
```

Running your checkout inside Claude Code is covered in
[docs/development.md](docs/development.md).

## 4. Pull request rules

Every pull request should:

- Explain the problem being solved and describe the implementation.
- Include relevant tests.
- Include screenshots or sample output for UI or website changes.
- Explain any new dependency and its license.
- Call out security or privacy implications (new network access, new file
  writes, new data sent to agents).

The PR template walks through this. Pull requests need passing CI and
maintainer review before merging.

## 5. Licensing of contributions

itsdonebro uses different licenses for different parts of the repository:

| Part | License |
|---|---|
| Code: engine, MCP server, skill, scripts, website code | [Apache-2.0](LICENSE) |
| Documentation (`docs/`, README prose) and original website illustrations | [CC BY 4.0](LICENSE-docs) |
| The itsdonebro name and logo | Not licensed; see [TRADEMARKS.md](TRADEMARKS.md) |

By submitting a contribution, you agree that it is licensed under the license
of the part you are contributing to (for code, this is section 5 of the
Apache License). You confirm that you have the right to submit it under those
terms, and that it isn't subject to an employer or other agreement that
conflicts with them.

Do not submit code, assets, music or documentation copied from sources with
incompatible licenses.

## 6. Security

Do not report security vulnerabilities in public issues. Follow
[SECURITY.md](SECURITY.md).

## 7. Community

Be respectful, constructive and welcoming. Harassment, discrimination, abuse
and deliberate disruption are not accepted. See the
[Code of Conduct](CODE_OF_CONDUCT.md).
