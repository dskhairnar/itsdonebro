/**
 * stdout is the MCP JSON-RPC channel in server mode — every human-readable
 * message must go to stderr. Claude Code surfaces stderr in `/mcp` logs.
 */
export function log(msg: string): void {
  process.stderr.write(`[itsdonebro] ${msg}\n`);
}
