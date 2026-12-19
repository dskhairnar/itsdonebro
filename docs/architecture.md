# Architecture

```
Agent (Claude etc.)
  └─ packages/skill/video-editor   conversational editing workflow
       └─ packages/mcp-server      TypeScript MCP server (STDIO)
            └─ engine/python       frameflow engine → ffmpeg/ffprobe
                 └─ local disk     footage (read-only) + project dir
```

- The skill controls conversation and approvals; it contains **no** editing
  logic — it calls MCP tools.
- The MCP server translates tools into fixed `frameflow` subcommands —
  no arbitrary shell, paths confined to the project dir.
- The engine does all media work: probe, contact sheets, transcription,
  cutting, cards, transitions, audio ducking, rendering.
- Projects are resumable manifests (`project.json` + analysis/timeline/
  previews/exports dirs) per `packages/schemas`.
