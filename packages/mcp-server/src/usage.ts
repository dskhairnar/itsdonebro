import { appendFileSync, existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

/**
 * Token meter for what itsdonebro puts into the agent's context.
 *
 * The server can't see the agent's real bill (its own reasoning, chat,
 * images it opens). What it can measure exactly is the text it sends back
 * from every tool call, plus the arguments the agent sent in. Tokens are
 * estimated at ~4 characters per token, close for JSON/English across models.
 */
export const estimateTokens = (chars: number) => Math.ceil(chars / 4);

export interface UsageRecord {
  at: string;
  tool: string;
  in_tokens: number;   // arguments the agent wrote
  out_tokens: number;  // tool result the agent has to read
  error?: boolean;
}

const session: UsageRecord[] = [];
const logPath = (projectDir: string) => join(projectDir, "logs", "token_usage.jsonl");

export function recordUsage(
  tool: string, args: Record<string, unknown>, output: string, error = false, projectDir?: string,
): void {
  const rec: UsageRecord = {
    at: new Date().toISOString(),
    tool,
    in_tokens: estimateTokens(JSON.stringify(args ?? {}).length),
    out_tokens: estimateTokens(output.length),
    ...(error ? { error: true } : {}),
  };
  session.push(rec);
  const dir = typeof args?.project_dir === "string" ? args.project_dir : projectDir;
  if (dir && existsSync(join(dir, "logs"))) {
    try { appendFileSync(logPath(dir), JSON.stringify(rec) + "\n"); } catch { /* best effort */ }
  }
}

export function usageReport(projectDir?: string) {
  let records = session;
  let scope = "this server session";
  if (projectDir) {
    const p = logPath(projectDir);
    records = existsSync(p)
      ? readFileSync(p, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l) as UsageRecord)
      : [];
    scope = "whole project (all sessions)";
  }
  const byTool = new Map<string, { calls: number; in_tokens: number; out_tokens: number }>();
  for (const r of records) {
    const t = byTool.get(r.tool) ?? { calls: 0, in_tokens: 0, out_tokens: 0 };
    t.calls++; t.in_tokens += r.in_tokens; t.out_tokens += r.out_tokens;
    byTool.set(r.tool, t);
  }
  const in_tokens = records.reduce((s, r) => s + r.in_tokens, 0);
  const out_tokens = records.reduce((s, r) => s + r.out_tokens, 0);
  return {
    scope,
    estimate: "~4 chars/token; counts itsdonebro tool traffic only, not the agent's own reasoning, chat, or images it opens",
    calls: records.length,
    total_tokens: in_tokens + out_tokens,
    in_tokens,
    out_tokens,
    by_tool: [...byTool.entries()]
      .map(([tool, t]) => ({ tool, ...t, total: t.in_tokens + t.out_tokens }))
      .sort((a, b) => b.total - a.total),
    heaviest_calls: [...records]
      .sort((a, b) => b.out_tokens - a.out_tokens)
      .slice(0, 5)
      .map(({ at, tool, out_tokens }) => ({ at, tool, out_tokens })),
  };
}
