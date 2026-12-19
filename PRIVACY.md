# Privacy

**Short version:** itsdonebro processes your footage on your own computer.
The project collects nothing. There is no telemetry, no account, and no
itsdonebro server.

## What stays on your machine

Everything itsdonebro creates: source footage (read in place, never copied
out), transcripts, analysis, contact sheets, caches, project manifests,
previews and exports. These live in the project directory you choose, and
the engine lives in `~/.itsdonebro`. Delete them whenever you like.

## When itsdonebro uses the network

| When | What is contacted | What is sent |
|---|---|---|
| Installing / updating | npm registry (the package), PyPI (engine dependencies) | Standard package-download requests |
| First transcription | Hugging Face (Whisper model download, via faster-whisper) | A model-download request. **No audio is sent;** transcription runs locally |
| `fetch_music` | The URL your agent chose, after asking you | A download request identifying itself as `itsdonebro-frameflow` |

No footage, audio, transcript or project data is ever uploaded by
itsdonebro.

## Your AI agent

itsdonebro is driven by an AI agent you choose (for example Claude Code).
The agent receives what the tools return: summaries, transcript excerpts,
and contact-sheet images when it asks for them. That data goes to your AI
provider under **their** privacy terms, not ours. Review your provider's data
policy, especially for footage of other people.

## People in your footage

If your footage includes identifiable people, you are responsible for having
the consent the law requires where you live, both for processing (including
transcription) and for publishing. See the [Usage Policy](USAGE_POLICY.md).

## The website

itsdonebro.dev is a static site hosted on Vercel. It sets no cookies and
runs no analytics. Vercel processes standard request logs as the host.

## Changes

Any future feature that sends data off your machine will be opt-in, disclosed
here, and called out in the [changelog](CHANGELOG.md).
