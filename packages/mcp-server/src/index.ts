#!/usr/bin/env node
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { tools } from "./tools/index.js";

/**
 * itsdonebro MCP server — exposes the local frameflow editing engine to
 * any MCP-compatible agent over STDIO.
 *
 * Configure in your agent's MCP settings:
 *   "itsdonebro": { "command": "node", "args": ["<repo>/packages/mcp-server/dist/index.js"],
 *                   "env": { "FRAMEFLOW_BIN": "<venv>/bin/frameflow" } }
 */
const server = new McpServer({
  name: "itsdonebro",
  version: "0.1.0",
});

for (const t of tools) {
  server.tool(
    t.name,
    t.description,
    t.schema,
    async (args) => {
      try {
        const result = await t.run(args as Record<string, unknown>);
        return { content: [{ type: "text", text: JSON.stringify(result, null, 2) }] };
      } catch (err) {
        return {
          content: [{ type: "text", text: `error: ${(err as Error).message}` }],
          isError: true,
        };
      }
    },
  );
}

server.prompt(
  "edit-my-vlog",
  "Start a full video-editing session: point me at your footage folder and I'll review, transcribe, propose a story, and cut it — with your approval at every checkpoint.",
  () => ({
    messages: [{
      role: "user",
      content: { type: "text", text:
        "I want to edit a video from a folder of raw footage. Follow the video-editor skill: " +
        "create_project → import_media + generate_thumbnails → read my transcripts or transcribe_media → " +
        "review_clips → propose a story → ask me the Stage-3 questions → cut_clips → render_preview → " +
        "iterate with me → music → render_final. Ask before each checkpoint." },
    }],
  }),
);

await server.connect(new StdioServerTransport());
