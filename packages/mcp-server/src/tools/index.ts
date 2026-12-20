import { z } from "zod";
import { frameflow, insideProject } from "../engine.js";
import type { Extra } from "../bootstrap.js";

/**
 * Tool registry — every tool maps to a fixed frameflow subcommand.
 * The agent never gets a shell; it gets structured editing operations.
 * Long renders return a job handle for `get_preview_status`-style polling.
 */

export interface ToolDef {
  name: string;
  description: string;
  schema: z.ZodRawShape;
  run: (args: Record<string, unknown>) => Promise<unknown>;
}

const transitionArg = z
  .string()
  .regex(/^[a-z0-9]+$/)
  .default("none")
  .describe("none, or any ffmpeg xfade name. Calm/peaceful: fadeblack or dissolve with xfade_dur 0.8-1.2. Upbeat: fade, 0.4.");
const xfadeArg = z.number().min(0.1).max(3).default(0.4).describe("Crossfade seconds (ignored when transition is none)");

const projectArg = {
  project_dir: z.string().describe("Absolute path to the project directory (contains project.json)"),
};

export const tools: ToolDef[] = [
  // ── Project ────────────────────────────────────────────────────────────
  {
    name: "create_project",
    description: "Create a resumable editing project for a folder of source footage. Returns the manifest (project_id, dirs). Call first.",
    schema: {
      name: z.string(),
      source_dir: z.string().describe("Folder containing the raw footage"),
      workdir: z.string().describe("Where to create the project directory"),
    },
    run: (a) => frameflow(["create-project", a.name as string, "--source", a.source_dir as string, "--workdir", a.workdir as string]),
  },
  {
    name: "get_project",
    description: "Load a project manifest — resumable state: status, dirs, recorded decisions.",
    schema: { ...projectArg },
    run: (a) => frameflow(["get-project", a.project_dir as string]),
  },
  {
    name: "get_project_status",
    description: "Current pipeline stage and recorded user approvals for a project.",
    schema: { ...projectArg },
    run: async (a) => {
      const m = (await frameflow(["get-project", a.project_dir as string])) as Record<string, unknown>;
      return { status: m.status, decisions: m.decisions ?? [] };
    },
  },

  // ── Media ──────────────────────────────────────────────────────────────
  {
    name: "import_media",
    description: "Scan the project's source folder: probe every clip, md5-dedupe, write analysis/media_inventory.json.",
    schema: { ...projectArg },
    run: (a) => frameflow(["inspect-media", a.project_dir as string]),
  },
  {
    name: "inspect_media",
    description: "Alias of import_media — returns the clip inventory (durations, resolution, rotation tags, duplicates).",
    schema: { ...projectArg },
    run: (a) => frameflow(["inspect-media", a.project_dir as string]),
  },
  {
    name: "generate_thumbnails",
    description: "Generate contact sheets + raw orientation frames for every unique clip — the agent 'watches' footage by reading these.",
    schema: { ...projectArg },
    run: (a) => frameflow(["thumbnails", a.project_dir as string]),
  },
  {
    name: "get_contact_sheet",
    description: "Paths to a clip's contact sheet and raw orientation frame for visual review.",
    schema: { ...projectArg, clip_name: z.string().describe("Source filename, e.g. VID....mp4") },
    run: async (a) => {
      const name = (a.clip_name as string).replace(/\.\w+$/, "").replace(/[ ()]/g, "_").replace(/_+/g, "_").replace(/^_|_$/g, "");
      const dir = insideProject(a.project_dir as string, "analysis", "sheets");
      return { sheet: `${dir}/sheet_${name}.png`, raw: `${dir}/raw_${name}.jpg` };
    },
  },

  // ── Transcription ──────────────────────────────────────────────────────
  {
    name: "read_wispr_transcript",
    description: "Import an exported Wispr/SRT/VTT/JSON transcript file into the project's transcripts dir.",
    schema: {
      file: z.string().describe("Absolute path to the transcript file"),
      project_dir: z.string(),
      out_name: z.string().describe("Output name inside transcripts/, e.g. clip1.txt"),
    },
    run: async (a) => {
      const out = insideProject(a.project_dir as string, "transcripts", a.out_name as string);
      return frameflow(["read-transcript", a.file as string, "--out", out]);
    },
  },
  {
    name: "transcribe_media",
    description: "Transcribe all unique source clips locally with faster-whisper (the speech model is installed automatically on first use).",
    schema: {
      ...projectArg,
      model: z.string().default("small"),
      language: z.string().optional(),
      profile: z.enum(["default", "mixed"]).default("default")
        .describe("mixed = code-switched speech (e.g. Hindi+English): VAD off, no context carry-over. Use with model large-v3 and an explicit language; the default profile dropped/translated half the speech and looped phrases."),
      words: z.boolean().default(false).describe("Also save per-word timings (<name>.words.json) for snap_cuts"),
    },
    run: (a) => {
      const args = ["transcribe", a.project_dir as string, "--model", a.model as string,
        "--profile", a.profile as string];
      if (a.words) args.push("--words");
      if (a.language) args.push("--lang", a.language as string);
      // Install optional engine extras only for the passes that need them.
      const extras: Extra[] = [];
      if (!a.no_transcribe) extras.push("transcribe");
      if (a.scenes) extras.push("scenes");
      return frameflow(args, extras);
    },
  },
  {
    name: "get_transcript",
    description: "Read a clip's transcript file from the project's transcripts dir.",
    schema: { ...projectArg, name: z.string() },
    run: async (a) => {
      const { readFile } = await import("node:fs/promises");
      const p = insideProject(a.project_dir as string, "transcripts", a.name as string);
      return { transcript: await readFile(p, "utf8") };
    },
  },

  {
    name: "transcribe_window",
    description:
      "Transcribe just one time window of a source clip (seconds), with word timings. Use for long clips where a full pass is slow, or to re-check a passage that looked garbled. Times stay in source seconds.",
    schema: {
      ...projectArg,
      file: z.string().describe("Source clip path"),
      start: z.number(), end: z.number(),
      out_name: z.string().describe("e.g. clip_104-146.txt, saved under transcripts/"),
      model: z.string().default("large-v3"),
      language: z.string().optional(),
      profile: z.enum(["default", "mixed"]).default("mixed"),
    },
    run: (a) => {
      const out = insideProject(a.project_dir as string, "transcripts", a.out_name as string);
      const args = ["transcribe-window", a.file as string, "--start", String(a.start), "--end", String(a.end),
        "--out", out, "--model", a.model as string, "--profile", a.profile as string, "--words"];
      if (a.language) args.push("--lang", a.language as string);
      return frameflow(args, ["transcribe"]);
    },
  },
  {
    name: "snap_cuts",
    description:
      "Move a cut's start/end to the nearest pauses between words so sentences finish. Needs a .words.json from transcribe_media(words) or transcribe_window.",
    schema: {
      ...projectArg,
      words_file: z.string().describe("Name of a *.words.json under transcripts/"),
      start: z.number(), end: z.number(),
      min_gap: z.number().default(0.6),
    },
    run: (a) => frameflow(["snap-cuts", insideProject(a.project_dir as string, "transcripts", a.words_file as string),
      "--start", String(a.start), "--end", String(a.end), "--min-gap", String(a.min_gap)]),
  },
  {
    name: "find_silences",
    description:
      "List dead-air stretches in a clip (candidates for tightening, not verdicts: a long pause can be the emotional beat) plus the ranges that remain if all were cut.",
    schema: { file: z.string(), min_len: z.number().default(0.4), noise_db: z.number().default(-35) },
    run: (a) => frameflow(["find-silences", a.file as string, "--min", String(a.min_len), "--db", String(a.noise_db)]),
  },
  {
    name: "render_captioned_clip",
    description:
      "Cut one range of a source clip and burn in animated key-line captions (word-by-word, chosen words in gold), warm grade and slow push-in, with cleaned voice. Output is a ready 1080p30 clip saved in clips/ (use a NNN_name.mov name so render_preview includes it in order). Caption only the lines that matter; times are source seconds.",
    schema: {
      ...projectArg,
      src: z.string().describe("Source clip path"),
      start: z.number(), end: z.number(),
      out_name: z.string().describe("e.g. 003_alone.mov"),
      captions: z.array(z.object({
        text: z.string(), start: z.number(), end: z.number(),
        emph: z.array(z.string()).default([]),
        hold: z.number().default(1.0),
      })).default([]),
      grade: z.enum(["warm", "none"]).default("warm"),
      push_in: z.boolean().default(true),
      mute: z.boolean().default(false),
    },
    run: async (a) => {
      const { writeFile, mkdir } = await import("node:fs/promises");
      const out = insideProject(a.project_dir as string, "clips", a.out_name as string);
      const spec = insideProject(a.project_dir as string, "analysis", `captions_${a.out_name}.json`);
      await mkdir(insideProject(a.project_dir as string, "analysis"), { recursive: true });
      await writeFile(spec, JSON.stringify({ src: a.src, start: a.start, end: a.end, out, captions: a.captions,
        grade: a.grade, push_in: a.push_in, mute: a.mute }));
      return frameflow(["captions", spec]);
    },
  },
  {
    name: "make_title_card",
    description:
      "Render an animated title/end card (letters fade in one by one on a soft dark gradient) as a clip with silent audio, saved in clips/. Lines: text, y, size, weight light|regular|bold, spacing, t_in, stagger, fade, drift, color, or {rule:{y,w,t_in}} for the gold accent line.",
    schema: {
      ...projectArg,
      out_name: z.string().describe("e.g. 001_title.mov"),
      duration_s: z.number().default(7),
      lines: z.array(z.record(z.string(), z.unknown())),
    },
    run: async (a) => {
      const { writeFile, mkdir } = await import("node:fs/promises");
      const out = insideProject(a.project_dir as string, "clips", a.out_name as string);
      const spec = insideProject(a.project_dir as string, "analysis", `title_${a.out_name}.json`);
      await mkdir(insideProject(a.project_dir as string, "analysis"), { recursive: true });
      await writeFile(spec, JSON.stringify({ lines: a.lines }));
      return frameflow(["title-card", spec, "--out", out, "--dur", String(a.duration_s)]);
    },
  },
  {
    name: "qa_export",
    description:
      "Check a delivered file by measurement (decodes cleanly, resolution, length, audio/video sync, loudness, true-peak headroom) and write a contact sheet of the first/last frames and every join in qa/. Look at the sheet; a clean number is not the same as a clean picture.",
    schema: {
      ...projectArg,
      file: z.string().describe("Export path (inside the project exports/)"),
      joins: z.array(z.number()).default([]).describe("Timeline seconds where clips join"),
    },
    run: async (a) => {
      const { mkdir } = await import("node:fs/promises");
      await mkdir(insideProject(a.project_dir as string, "qa"), { recursive: true });
      const sheet = insideProject(a.project_dir as string, "qa", "qa_sheet.png");
      const v = await frameflow(["validate-export", a.file as string]);
      const s = await frameflow(["qa-sheet", a.file as string, "--out", sheet, "--joins", (a.joins as number[]).join(",")]);
      return { validation: v, sheet: s };
    },
  },

  // ── Review ─────────────────────────────────────────────────────────────
  {
    name: "review_clips",
    description: "Run automated quality checks (darkness, silence, resolution) and write analysis/review_report.{json,md}.",
    schema: { ...projectArg },
    run: (a) => frameflow(["review", a.project_dir as string]),
  },
  {
    name: "generate_clip_inventory",
    description: "Read the full clip inventory + review report the agent uses to propose the story.",
    schema: { ...projectArg },
    run: async (a) => {
      const { readFile } = await import("node:fs/promises");
      const p = insideProject(a.project_dir as string, "analysis", "media_inventory.json");
      return JSON.parse(await readFile(p, "utf8"));
    },
  },

  // ── Progressive analysis (two-pass) ────────────────────────────────────
  {
    name: "analyze_media",
    description:
      "Pass 1: fully local analysis — inventory, cached transcripts, optional scene detection + scene frames, quality flags, review report, and a compact project summary. Returns just the summary location + counts; the agent reads the summary next.",
    schema: {
      ...projectArg,
      scenes: z.boolean().default(false),
      no_transcribe: z.boolean().default(false),
      model: z.string().default("small"),
      language: z.string().optional(),
    },
    run: (a) => {
      const args = ["analyze", a.project_dir as string];
      if (a.scenes) args.push("--scenes");
      if (a.no_transcribe) args.push("--no-transcribe");
      args.push("--model", a.model as string);
      if (a.language) args.push("--lang", a.language as string);
      // Install optional engine extras only for the passes that need them.
      const extras: Extra[] = [];
      if (!a.no_transcribe) extras.push("transcribe");
      if (a.scenes) extras.push("scenes");
      return frameflow(args, extras);
    },
  },
  {
    name: "get_project_summary",
    description:
      "Level-3 agent context: clip one-liners, speech ratios, quality warnings, speech candidates. This is the default context — NOT full transcripts.",
    schema: { ...projectArg },
    run: (a) => frameflow(["summary", a.project_dir as string]),
  },
  {
    name: "get_clip_details",
    description: "Full detail for ONE clip: inventory row, quality, scenes, candidates, plus paths to its transcript file and contact sheet.",
    schema: { ...projectArg, clip_id: z.string() },
    run: (a) => frameflow(["clip-details", a.project_dir as string, a.clip_id as string]),
  },
  {
    name: "get_transcript_excerpt",
    description: "Transcript for one clip restricted to a timestamp window — never dumps the full transcript.",
    schema: {
      ...projectArg,
      clip_name: z.string().describe("Source filename or its stem"),
      start_s: z.number(), end_s: z.number(),
    },
    run: (a) => frameflow(["transcript-excerpt", a.project_dir as string,
      a.clip_name as string, "--start", String(a.start_s),
      "--end", String(a.end_s)]),
  },

  // ── Planning ───────────────────────────────────────────────────────────
  {
    name: "generate_storyboard",
    description: "Save the agent-proposed scene arrangement (scenes.json) to analysis/storyboard.json and record it as a decision.",
    schema: {
      ...projectArg,
      scenes_json: z.string().describe("Path to scenes JSON written by the agent"),
    },
    run: (a) => frameflow(["storyboard", a.project_dir as string, "--scenes", a.scenes_json as string]),
  },
  {
    name: "save_editing_decisions",
    description: "Record an approved user decision (questionnaire answers, re-cut notes) into the project manifest.",
    schema: {
      ...projectArg,
      stage: z.string(),
      decision: z.string().describe("JSON string of the decision payload"),
      approved: z.boolean().default(false),
    },
    run: async (a) => {
      const { readFile, writeFile } = await import("node:fs/promises");
      const pj = insideProject(a.project_dir as string, "project.json");
      const m = JSON.parse(await readFile(pj, "utf8"));
      m.decisions = m.decisions ?? [];
      m.decisions.push({
        stage: a.stage, decision: JSON.parse(a.decision as string),
        approved: a.approved, at: new Date().toISOString(),
      });
      await writeFile(pj, JSON.stringify(m, null, 2));
      return { recorded: true, count: m.decisions.length };
    },
  },

  // ── Editing ────────────────────────────────────────────────────────────
  {
    name: "cut_clips",
    description: "Cut the APPROVED ranges (edit_plan.json) into normalized clips + timeline/draft_NN.json. Never overwrites originals.",
    schema: {
      ...projectArg,
      plan_json: z.string().describe("Path to the approved edit plan JSON"),
    },
    run: (a) => frameflow(["cut", a.project_dir as string, "--plan", a.plan_json as string]),
  },
  {
    name: "assemble_timeline",
    description: "Read the latest timeline draft (ordered clips + chapters).",
    schema: { ...projectArg },
    run: async (a) => {
      const { readdir, readFile } = await import("node:fs/promises");
      const dir = insideProject(a.project_dir as string, "timeline");
      const drafts = (await readdir(dir)).filter((f) => f.startsWith("draft_")).sort();
      if (!drafts.length) return { error: "no timeline drafts yet — run cut_clips" };
      return JSON.parse(await readFile(`${dir}/${drafts[drafts.length - 1]}`, "utf8"));
    },
  },
  {
    name: "reorder_clips",
    description: "Apply a new clip order to the latest timeline draft (agent passes the new sequence of clip_ids).",
    schema: { ...projectArg, order: z.array(z.string()) },
    run: async (a) => {
      const { readdir, readFile, writeFile } = await import("node:fs/promises");
      const dir = insideProject(a.project_dir as string, "timeline");
      const drafts = (await readdir(dir)).filter((f) => f.startsWith("draft_")).sort();
      const latest = drafts[drafts.length - 1];
      const tl = JSON.parse(await readFile(`${dir}/${latest}`, "utf8"));
      const order = a.order as string[];
      const byId = new Map(tl.clips.map((c: Record<string, string>) => [c.clip_id, c]));
      tl.clips = order.map((id) => {
        const c = byId.get(id);
        if (!c) throw new Error(`unknown clip_id ${id}`);
        return c;
      });
      const next = `draft_${String(drafts.length + 1).padStart(2, "0")}.json`;
      tl.timeline_id = next.replace(".json", "");
      await writeFile(`${dir}/${next}`, JSON.stringify(tl, null, 2));
      return { timeline: `${dir}/${next}`, clips: tl.clips.length };
    },
  },

  // ── Transitions ────────────────────────────────────────────────────────
  {
    name: "apply_transitions",
    description: "Set a transition on the latest timeline (currently 'fade' or 'none' between all clips).",
    schema: {
      ...projectArg,
      transition: z.enum(["none", "fade"]),
      duration_s: z.number().default(0.4),
    },
    run: async (a) => {
      const { readdir, readFile, writeFile } = await import("node:fs/promises");
      const dir = insideProject(a.project_dir as string, "timeline");
      const drafts = (await readdir(dir)).filter((f) => f.startsWith("draft_")).sort();
      const latest = drafts[drafts.length - 1];
      const tl = JSON.parse(await readFile(`${dir}/${latest}`, "utf8"));
      tl.transition = { type: a.transition, duration_s: a.duration_s };
      await writeFile(`${dir}/${latest}`, JSON.stringify(tl, null, 2));
      return { applied: a.transition, timeline: `${dir}/${latest}` };
    },
  },
  {
    name: "configure_intro",
    description: "Generate the intro card PNG (assets/intro.png) — big title + subtitle line.",
    schema: {
      ...projectArg,
      title: z.string(), subtitle: z.string(),
      style: z.enum(["minimal", "poppins"]).default("minimal"),
    },
    run: async (a) => {
      const out = insideProject(a.project_dir as string, "assets", "intro.png");
      return frameflow(["make-card", "--type", "intro", "--title", a.title as string,
        "--sub", a.subtitle as string, "--style", a.style as string, "--out", out]);
    },
  },
  {
    name: "configure_outro",
    description: "Generate the endcard PNG (assets/endcard.png).",
    schema: {
      ...projectArg,
      title: z.string(), subtitle: z.string().default(""),
      style: z.enum(["minimal", "poppins"]).default("minimal"),
    },
    run: async (a) => {
      const out = insideProject(a.project_dir as string, "assets", "endcard.png");
      return frameflow(["make-card", "--type", "endcard", "--title", a.title as string,
        "--sub", a.subtitle as string, "--style", a.style as string, "--out", out]);
    },
  },

  // ── Audio / music ──────────────────────────────────────────────────────
  {
    name: "list_music",
    description: "List audio files in a folder with each track's recorded license (user-supplied tracks have none; confirm rights with the user).",
    schema: { dir: z.string() },
    run: (a) => frameflow(["music-list", a.dir as string]),
  },
  {
    name: "fetch_music",
    description:
      "Download a music track from a direct audio URL and record its license next to the file (<file>.license.json). " +
      "Licenses are per track, not per website: open the specific track's page, confirm its license allows this use, " +
      "and pass the license name and URL. Refuses to download without them. Get the user's OK first.",
    schema: {
      ...projectArg,
      url: z.string().describe("Direct audio file URL"),
      file_name: z.string().describe("File name to save under <project>/assets/music/, e.g. upbeat.mp3"),
      license_name: z.string().describe("License of this specific track, as stated on its page"),
      license_url: z.string().describe("URL of that license's terms"),
      provider: z.string().optional().describe("Site or artist providing the track"),
      source_url: z.string().optional().describe("The track's page URL (not the audio file)"),
      track_id: z.string().optional(),
      attribution_required: z.boolean().default(false),
      attribution_text: z.string().optional().describe("Exact credit line the license requires"),
    },
    run: (a) => {
      const out = insideProject(a.project_dir as string, "assets", "music", a.file_name as string);
      const args = ["music-fetch", a.url as string, "--out", out,
        "--license-name", a.license_name as string, "--license-url", a.license_url as string];
      if (a.provider) args.push("--provider", a.provider as string);
      if (a.source_url) args.push("--source-url", a.source_url as string);
      if (a.track_id) args.push("--track-id", a.track_id as string);
      if (a.attribution_required) args.push("--attribution-required");
      if (a.attribution_text) args.push("--attribution-text", a.attribution_text as string);
      return frameflow(args);
    },
  },
  {
    name: "build_music_bed",
    description: "Normalize + concat tracks into a looped music bed trimmed to the timeline length.",
    schema: {
      ...projectArg,
      files: z.array(z.string()).describe("Track files to concatenate (read-only inputs)"),
      duration_s: z.number(),
      out_name: z.string().default("bed.m4a").describe("Saved under <project>/assets/music/"),
    },
    run: (a) => {
      const out = insideProject(a.project_dir as string, "assets", "music", a.out_name as string);
      return frameflow(["music-bed", ...(a.files as string[]), "--dur", String(a.duration_s), "--out", out]);
    },
  },
  {
    name: "configure_audio_ducking",
    description: "Store music ducking config on the timeline (level, duck on/off).",
    schema: {
      ...projectArg,
      volume: z.number().min(0).max(1).default(0.35),
      duck: z.boolean().default(true),
    },
    run: async (a) => {
      const { readdir, readFile, writeFile } = await import("node:fs/promises");
      const dir = insideProject(a.project_dir as string, "timeline");
      const drafts = (await readdir(dir)).filter((f) => f.startsWith("draft_")).sort();
      const latest = drafts[drafts.length - 1];
      const tl = JSON.parse(await readFile(`${dir}/${latest}`, "utf8"));
      tl.music = { ...(tl.music ?? {}), volume: a.volume, duck: a.duck };
      await writeFile(`${dir}/${latest}`, JSON.stringify(tl, null, 2));
      return { music: tl.music };
    },
  },

  // ── Preview / export ───────────────────────────────────────────────────
  {
    name: "render_preview",
    description: "Render preview.mp4 into previews/ — concat + baked cards + optional transitions + ducked music.",
    schema: {
      ...projectArg,
      transition: transitionArg,
      music: z.string().optional(),
      xfade_dur: xfadeArg,
      music_vol: z.number().default(0.35),
      duck: z.boolean().default(true),
      cards_json: z.string().optional(),
      intro: z.boolean().default(false),
      out: z.string().optional(),
    },
    run: (a) => {
      const args = ["render", a.project_dir as string,
        "--transition", a.transition as string,
        "--xfade-dur", String(a.xfade_dur),
        "--music-vol", String(a.music_vol)];
      if (a.music) args.push("--music", a.music as string);
      if (!a.duck) args.push("--no-duck");
      if (a.cards_json) args.push("--cards", a.cards_json as string);
      if (a.intro) args.push("--intro");
      if (a.out) args.push("--out", a.out as string);
      return frameflow(args);
    },
  },
  {
    name: "get_preview_status",
    description: "Poll a render job's progress (for async submissions).",
    schema: { ...projectArg, job_id: z.string() },
    run: (a) => frameflow(["render-status", a.project_dir as string, a.job_id as string]),
  },
  {
    name: "get_preview_asset",
    description: "Return the preview mp4 path plus a file:// URI fallback for hosts without inline video.",
    schema: { ...projectArg, name: z.string().default("preview.mp4") },
    run: async (a) => {
      const p = insideProject(a.project_dir as string, "previews", a.name as string);
      return { path: p, file_uri: `file://${p}` };
    },
  },
  {
    name: "render_final",
    description: "Render the final export to exports/ after user approval, then validate it.",
    schema: {
      ...projectArg,
      out_name: z.string().default("final.mp4"),
      transition: transitionArg,
      music: z.string().optional(),
      xfade_dur: xfadeArg,
      music_vol: z.number().default(0.35),
      duck: z.boolean().default(true),
      cards_json: z.string().optional(),
      intro: z.boolean().default(false),
      overwrite: z.boolean().default(false).describe("Replace an existing export of the same name. Only set after the user agrees."),
    },
    run: async (a) => {
      const out = insideProject(a.project_dir as string, "exports", a.out_name as string);
      const { existsSync } = await import("node:fs");
      if (existsSync(out) && !a.overwrite) {
        throw new Error(
          `exports/${a.out_name} already exists. Ask the user whether to replace it (then pass overwrite: true) or choose a new out_name.`,
        );
      }
      const args = ["render", a.project_dir as string,
        "--transition", a.transition as string,
        "--xfade-dur", String(a.xfade_dur),
        "--music-vol", String(a.music_vol), "--out", out];
      if (a.music) args.push("--music", a.music as string);
      if (!a.duck) args.push("--no-duck");
      if (a.cards_json) args.push("--cards", a.cards_json as string);
      if (a.intro) args.push("--intro");
      const r = await frameflow(args);
      const v = await frameflow(["validate-export", out]);
      return { render: r, validation: v };
    },
  },
  {
    name: "get_export_status",
    description: "Validate a rendered export (duration, resolution, size).",
    schema: { file: z.string() },
    run: (a) => frameflow(["validate-export", a.file as string]),
  },
];
