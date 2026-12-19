import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { SKILL_DIR } from "./paths.js";

/** All markdown files of the bundled video-editor skill, relative paths. */
export function skillFiles(): string[] {
  const out: string[] = [];
  const walk = (d: string) => {
    for (const f of readdirSync(d)) {
      const p = join(d, f);
      if (statSync(p).isDirectory()) walk(p);
      else if (f.endsWith(".md")) out.push(relative(SKILL_DIR, p).split("\\").join("/"));
    }
  };
  try {
    walk(SKILL_DIR);
  } catch {
    /* skill not bundled */
  }
  return out.sort((a, b) => (a === "SKILL.md" ? -1 : b === "SKILL.md" ? 1 : a.localeCompare(b)));
}

export function readSkillFile(rel: string): string {
  if (!skillFiles().includes(rel)) throw new Error(`unknown guide file: ${rel}`);
  const text = readFileSync(join(SKILL_DIR, rel), "utf8");
  // Drop YAML frontmatter — it's metadata for skill loaders, not guidance.
  return text.replace(/^---\n[\s\S]*?\n---\n/, "");
}

/**
 * Short server instructions. Claude Code injects these into the agent's
 * context when the server connects, so the agent knows to load the full
 * editing guide before touching footage — no separate skill install needed.
 */
export const SERVER_INSTRUCTIONS = `itsdonebro is a local video editor. A Python engine on the user's machine does all processing (probe, transcribe, review, cut, render); you direct the edit.

Before starting any editing session, call get_editing_guide with file "SKILL.md" and follow it. Key rules:
- Never decide story, cuts or music alone — there are three user approval checkpoints (story, first cut, music). Record each approval with save_editing_decisions.
- Source footage is read-only; everything is written inside the project directory.
- Start with create_project, then import_media, then analyze_media/get_project_summary. Drill into clips only when needed.
- Keep token use low: summaries before details, excerpts over full transcripts. get_token_usage reports what tool calls have cost; share its summary at the end of an edit.
- The first tool call may take a minute while the local engine installs; transcription downloads a speech model on first use.
- If something fails with a missing dependency, call doctor and show the user the fix it suggests.`;
