# Architecture

> **Scripts process the footage. The agent only makes decisions that
> require understanding, creativity, or user interaction.**

itsdonebro is a local video-processing pipeline with an AI director on top —
not an AI model doing all the video work. Target: ~90–95% of mechanical
processing local, ~5–10% agent involvement for creative decisions (a
design target, not a measured token claim).

```
Agent (Claude or any MCP-compatible agent)
  └─ packages/skill/video-editor   conversational editing workflow
       └─ packages/mcp-server      TypeScript MCP server (STDIO)
            └─ engine/python       itsdonebro engine → ffmpeg/ffprobe
                 └─ local disk     footage (read-only) + project dir
```

## The three layers

1. **Local engine** — every repetitive/computational task: scanning,
   ffprobe metadata, audio extraction, transcription, scene detection,
   frame sampling, quality metrics, timestamp matching, cutting, mixing,
   rendering, export validation.
2. **MCP server** — small targeted tools returning *references and
   summaries, never whole files*. Confined to the project dir (symlinks
   included); a fixed allowlist of engine subcommands; no arbitrary shell.
3. **Skill** — storytelling, questionnaires, creative choices, approvals.

## Two-pass analysis

**Pass 1 — automatic, no agent** (the `analyze_media` tool):
inventory → cached transcripts → scene detection → scene frames
(open/mid/close + extras on long scenes) → quality flags → review report →
Level-3 project summary. Results are cached by file-md5 + settings hash —
re-running after a music-only change costs nothing.

**Pass 2 — agent creative pass:**
the agent reads the Level-3 summary and drills down *on demand*:
`get_clip_details` (one clip), `get_transcript_excerpt` (a timestamp
window), `get_contact_sheet` (frames). It proposes a storyboard; the user
approves before the first cut.

## Three data levels

| Level | Artifact | Sent to agent? |
|---|---|---|
| L1 | `transcripts/*.txt` — full segments | Never wholesale |
| L2 | `analysis/review_report.json` — per-clip analysis | On request, per clip |
| L3 | `analysis/project_summary.json` — counts, one-liners, warnings | Always — the default context |

## Token-saving policy

- Never send full transcripts unless explicitly requested.
- Never send every extracted frame — sheets first, singles on demand.
- Never ask the agent to compute what a script can compute.
- Never reprocess unchanged source files (hash-keyed cache in `.cache/`).
- Local models (optional Ollama) produce Level-2 summaries; they cost CPU,
  not tokens.

## Confidence-based analysis

Every automated result carries a confidence; the response policy is:

| Confidence | Action |
|---|---|
| High | Accept provisionally |
| Medium | Gather more evidence (more frames, longer excerpt) |
| Low | Deeper local analysis or agent review |
| Creative call regardless | Ask the user |

Quality flags are **warnings, not verdicts** — a dark or shaky clip can
still be the best moment. Nothing auto-excludes footage; `review_required`
means "look before deciding."

## Two quality standards, kept separate

- **Technical** (automated): timestamps, audio sync, resolution, no black
  frames, valid export.
- **Creative** (agent + user): story, pacing, transitions, music fit.
  A technically perfect video can still be a bad video.

## Rendering rules

- Originals are never overwritten; all output lands in `clips/`,
  `previews/`, `exports/`.
- Avoid repeated lossy re-encode: preview renders are single-pass;
  timeline edits don't reprocess analysis.
- Defaults: 1080p30, h264 crf18, aac 192k — preserve source res/fps when
  the user asks.
- `validate-export` checks size, duration, resolution after every render.
