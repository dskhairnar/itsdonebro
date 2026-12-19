import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { tools } from "./tools/index.js";
import { systemTools } from "./tools/system.js";
import { ensureEngine } from "./bootstrap.js";
import { readSkillFile, SERVER_INSTRUCTIONS } from "./skill.js";
import { PKG_VERSION } from "./paths.js";
import { log } from "./log.js";
import { recordUsage } from "./usage.js";

/**
 * itsdonebro MCP server — exposes the local frameflow editing engine to
 * any MCP-compatible agent over STDIO.
 *
 *   claude mcp add --scope user itsdonebro -- npx -y itsdonebro
 */
export async function startServer(): Promise<void> {
  const server = new McpServer(
    { name: "itsdonebro", version: PKG_VERSION },
    { instructions: SERVER_INSTRUCTIONS },
  );

  for (const t of [...systemTools, ...tools]) {
    server.tool(t.name, t.description, t.schema, async (args) => {
      const a = args as Record<string, unknown>;
      try {
        const result = await t.run(a);
        // Compact JSON: pretty-printing costs ~25% more tokens for the agent.
        const text = JSON.stringify(result);
        // create_project has no project_dir arg yet; take it from the result.
        const created = (result as { project_dir?: unknown } | null)?.project_dir;
        recordUsage(t.name, a, text, false, typeof created === "string" ? created : undefined);
        return { content: [{ type: "text", text }] };
      } catch (err) {
        const text = `error: ${(err as Error).message}`;
        recordUsage(t.name, a, text, true);
        return { content: [{ type: "text", text }], isError: true };
      }
    });
  }

  server.prompt(
    "edit-my-vlog",
    "Start a full video-editing session: point me at your footage folder and I'll review, transcribe, propose a story, and cut it — with your approval at every checkpoint.",
    () => {
      let guide = "";
      try {
        guide = readSkillFile("SKILL.md");
      } catch { /* not bundled */ }
      return {
        messages: [{
          role: "user",
          content: {
            type: "text",
            text:
              "I want to edit a video from a folder of raw footage. Follow this editing guide exactly, " +
              "asking me before each checkpoint.\n\n" + guide,
          },
        }],
      };
    },
  );

  await server.connect(new StdioServerTransport());
  log(`server v${PKG_VERSION} ready`);

  // Warm the engine in the background so the first real tool call is fast.
  // Failures surface later on the tool call (and via `doctor`).
  ensureEngine().catch((e) => log(`engine not ready yet: ${(e as Error).message}`));
}
