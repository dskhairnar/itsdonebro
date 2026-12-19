import { z } from "zod";
import { checkPrereqs, engineStatus, ensureEngine } from "../bootstrap.js";
import { readSkillFile, skillFiles } from "../skill.js";
import { PKG_VERSION } from "../paths.js";
import type { ToolDef } from "./index.js";
import { usageReport } from "../usage.js";

export const systemTools: ToolDef[] = [
  {
    name: "get_token_usage",
    description: "Estimated tokens itsdonebro tool calls have added to your context: total, per tool, heaviest calls. Pass project_dir for the whole project across sessions; omit for this session. Show the summary to the user at the end of an edit. Fewer tokens is better.",
    schema: { project_dir: z.string().optional() },
    run: async (a) => usageReport(a.project_dir as string | undefined),
  },
  {
    name: "doctor",
    description: "Check local prerequisites (ffmpeg, ffprobe, Python/uv) and the managed engine install. Call when a tool fails with a missing dependency; show the user any 'fix' commands.",
    schema: {},
    run: async () => {
      const checks = await checkPrereqs();
      return { version: PKG_VERSION, ok: checks.every((c) => c.ok), checks, engine: engineStatus() };
    },
  },
  {
    name: "setup_engine",
    description: "Install (or verify) the local editing engine now instead of on first use. Pass transcribe=true to also install local speech-to-text.",
    schema: { transcribe: z.boolean().default(false) },
    run: async (a) => {
      const bin = await ensureEngine(a.transcribe ? ["transcribe"] : []);
      return { ready: true, frameflow: bin, engine: engineStatus() };
    },
  },
  {
    name: "get_editing_guide",
    description: "Read the itsdonebro video-editing guide (the editing workflow, approval questionnaires, file formats). Start every editing session by reading SKILL.md.",
    schema: {
      file: z.string().default("SKILL.md").describe(`One of: ${skillFiles().join(", ") || "SKILL.md"}`),
    },
    run: async (a) => ({ file: a.file, files: skillFiles(), content: readSkillFile(a.file as string) }),
  },
];
