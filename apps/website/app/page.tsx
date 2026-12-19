import Link from "next/link";
import { Nav } from "@/components/Nav";
import { Footer } from "@/components/Footer";
import { CopyCommand } from "@/components/CopyCommand";
import { SessionDemo } from "@/components/SessionDemo";
import { ConnectArt, DirectArt, ExportArt } from "@/components/Illustrations";
import { CONNECT_COMMAND, GITHUB_URL } from "@/components/site";

export default function Home() {
  return (
    <>
      <Nav />
      <main>
        <Hero />
        <How />
        <Architecture />
        <Features />
        <Trust />
        <FinalCta />
      </main>
      <Footer />
    </>
  );
}

/* ── Hero ──────────────────────────────────────────────────────────────── */

function Hero() {
  return (
    <section className="relative overflow-hidden">
      <div className="grid-bg pointer-events-none absolute inset-0" />
      <div className="pointer-events-none absolute left-1/2 top-[-280px] h-[560px] w-[900px] -translate-x-1/2 rounded-full bg-done/[0.07] blur-[120px]" />

      <div className="section relative grid items-center gap-14 pb-20 pt-16 md:pt-24 lg:grid-cols-[1.02fr_1fr] lg:gap-12">
        <div className="min-w-0">
          <p className="eyebrow flex flex-wrap items-center gap-x-2.5 gap-y-1">
            <span className="text-done">Open source</span>
            <span className="text-zinc-700">·</span> Local first
            <span className="text-zinc-700">·</span> MCP powered
          </p>
          <h1 className="text-gradient mt-5 text-[44px] font-semibold leading-[1.02] tracking-[-0.035em] sm:text-6xl lg:text-[68px]">
            Your footage.
            <br />
            Your agent.
            <br />
            Your finished film.
          </h1>
          <p className="mt-6 max-w-xl text-[17px] leading-relaxed text-zinc-400">
            itsdonebro is an AI video editor that runs on your machine. Your agent directs the
            edit; a local engine analyzes, cuts and renders. Your footage is never uploaded.
          </p>

          <div id="connect" className="mt-9 max-w-xl scroll-mt-24">
            <div className="mb-2.5 flex items-center justify-between">
              <span className="eyebrow">Connect with Claude Code · one command</span>
            </div>
            <CopyCommand command={CONNECT_COMMAND} />
            <p className="mt-2.5 text-[12.5px] text-zinc-500">
              No repository cloning. No manual MCP config. Needs Node 20+ and FFmpeg;{" "}
              <Link href="/docs" className="text-zinc-300 underline decoration-white/20 underline-offset-2 hover:decoration-done">
                full install guide
              </Link>
              .
            </p>
          </div>

          <div className="mt-8 flex flex-wrap items-center gap-3">
            <Link
              href="/#how"
              className="flex h-10 items-center rounded-lg border border-white/10 px-4 text-[14px] text-zinc-200 transition hover:border-white/25 hover:bg-white/[0.03]"
            >
              Explore how it works →
            </Link>
            <a
              href={GITHUB_URL}
              className="flex h-10 items-center gap-2 rounded-lg px-3 text-[14px] text-zinc-400 transition hover:text-white"
            >
              <GitHubIcon /> Star on GitHub
            </a>
          </div>

          <ul className="mt-10 flex flex-wrap gap-x-6 gap-y-2 text-[13px] text-zinc-500">
            {["No cloud footage uploads", "Claude Code ready", "Works with any MCP agent"].map((b) => (
              <li key={b} className="flex items-center gap-2">
                <span className="text-done">✓</span>
                {b}
              </li>
            ))}
          </ul>
        </div>

        <div className="relative min-w-0">
          <div className="pointer-events-none absolute -inset-6 rounded-[28px] bg-gradient-to-b from-done/[0.08] to-transparent blur-2xl" />
          <SessionDemo />
          <p className="mt-3 text-center font-mono text-[11px] text-zinc-600">
            Illustrative session · every step runs on your machine
          </p>
        </div>
      </div>
    </section>
  );
}

/* ── How it works ──────────────────────────────────────────────────────── */

function How() {
  const steps = [
    {
      n: "01",
      title: "Connect",
      body: "One command registers itsdonebro with Claude Code. Point your agent at a folder of footage. It stays where it is.",
      art: <ConnectArt />,
    },
    {
      n: "02",
      title: "Direct",
      body: "Your agent watches everything, then proposes a story. You approve the story, the first cut and the music before anything is final.",
      art: <DirectArt />,
    },
    {
      n: "03",
      title: "Export",
      body: "The local engine cuts, mixes, ducks the music and renders. The finished film lands in your project folder, validated.",
      art: <ExportArt />,
    },
  ];
  return (
    <section id="how" className="scroll-mt-16 border-t border-white/[0.06] py-24 md:py-32">
      <div className="section">
        <SectionHeading
          eyebrow="How it works"
          title="Three steps from raw clips to a finished cut."
          body="You talk. Your agent directs. Your machine does the editing."
        />
        <div className="mt-14 grid gap-5 md:grid-cols-3">
          {steps.map((s) => (
            <article key={s.n} className="panel group flex flex-col overflow-hidden transition hover:border-white/[0.12]">
              <div className="h-[210px] border-b border-white/[0.06] bg-ink-950/50">{s.art}</div>
              <div className="p-6">
                <p className="font-mono text-[12px] text-done">{s.n}</p>
                <h3 className="mt-2 text-xl font-semibold tracking-tight">{s.title}</h3>
                <p className="mt-2 text-[14px] leading-relaxed text-zinc-400">{s.body}</p>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}

/* ── Architecture ──────────────────────────────────────────────────────── */

function Architecture() {
  const layers = [
    {
      k: "Skill",
      t: "Editing workflow",
      d: "The creative playbook: watch first, propose a story, ask at three checkpoints, never decide alone.",
      c: "text-clip-violet",
    },
    {
      k: "MCP",
      t: "Agent interface",
      d: "A local stdio server exposing 36 structured editing tools. No shell access, fixed commands only.",
      c: "text-clip-sky",
    },
    {
      k: "Engine",
      t: "Python + FFmpeg",
      d: "Probe, transcription (Whisper), scene detection, quality review, cutting, mixing and rendering.",
      c: "text-clip-amber",
    },
    {
      k: "Disk",
      t: "Local storage",
      d: "Footage, cache, transcripts, project state and exports. All on your drive, cached by file hash.",
      c: "text-done",
    },
  ];
  return (
    <section className="border-t border-white/[0.06] py-24 md:py-32">
      <div className="section grid gap-14 lg:grid-cols-[0.9fr_1.1fr] lg:items-center">
        <div>
          <SectionHeading
            eyebrow="Architecture"
            title="The agent decides. Scripts do the work."
            body="Most AI video tools upload your footage to a server. itsdonebro inverts that: the heavy lifting runs locally, and the agent only sees compact summaries, so it spends tokens on taste, not on pixels."
          />
          <div className="mt-8 rounded-xl border border-white/[0.07] bg-ink-900/60 p-4 font-mono text-[12px] leading-relaxed text-zinc-500">
            <p>
              <span className="text-zinc-300">Pass 1 · local</span> scan, transcribe, scene-detect, quality-check → project summary
            </p>
            <p className="mt-1">
              <span className="text-zinc-300">Pass 2 · agent</span> read the summary, drill into clips only when needed → story
            </p>
          </div>
        </div>

        <div className="relative">
          <div className="panel p-5">
            <div className="flex items-center gap-3 rounded-xl border border-white/[0.07] bg-ink-850 px-4 py-3">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-white/[0.06] text-sm">✦</span>
              <div>
                <p className="text-[14px] font-medium">Claude Code / any MCP agent</p>
                <p className="text-[12px] text-zinc-500">Reasons over summaries, asks you, decides with you</p>
              </div>
            </div>
            <div className="mx-auto h-6 w-px bg-gradient-to-b from-white/20 to-done/50" />
            <div className="relative rounded-xl border border-dashed border-done/30 p-3 pt-6">
              <span className="absolute -top-2.5 left-4 bg-ink-900 px-2 font-mono text-[10px] uppercase tracking-wider text-done">
                Your machine
              </span>
              <div className="space-y-2">
                {layers.map((l) => (
                  <div key={l.k} className="flex gap-4 rounded-lg border border-white/[0.06] bg-ink-950/70 px-4 py-3">
                    <span className={`w-14 shrink-0 font-mono text-[11px] uppercase tracking-wider ${l.c}`}>{l.k}</span>
                    <div>
                      <p className="text-[13.5px] font-medium text-zinc-100">{l.t}</p>
                      <p className="mt-0.5 text-[12.5px] leading-relaxed text-zinc-500">{l.d}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

/* ── Features ──────────────────────────────────────────────────────────── */

function Features() {
  const features = [
    { t: "Watches everything first", d: "Contact sheets and transcripts for every clip before a single cut is proposed." },
    { t: "Local transcription", d: "Whisper runs on your machine. Bring your own SRT, VTT or Wispr transcripts too." },
    { t: "Two-pass analysis", d: "Scripts summarize; the agent drills into a clip only when it needs to. Fewer tokens, same evidence." },
    { t: "Flags, never vetoes", d: "Quality metrics flag dark or shaky clips, but they never decide story value. The best moment can be messy." },
    { t: "Music that ducks", d: "Build a music bed, and dialogue automatically ducks it. Intro cards, outro cards and transitions included." },
    { t: "Cached by file hash", d: "Unchanged footage is never reprocessed. Re-open a project tomorrow and pick up instantly." },
  ];
  return (
    <section id="features" className="scroll-mt-16 border-t border-white/[0.06] py-24 md:py-32">
      <div className="section">
        <SectionHeading
          eyebrow="Features"
          title="An editor's instincts, an engineer's pipeline."
          body="Built for vlogs, travel days, talks and anything shot on a phone or camera."
        />
        <div className="mt-14 grid gap-px overflow-hidden rounded-2xl border border-white/[0.07] bg-white/[0.07] sm:grid-cols-2 lg:grid-cols-3">
          {features.map((f, i) => (
            <div
              key={f.t}
              className="bg-ink-950 p-7 transition hover:bg-ink-900"
            >
              <p className="font-mono text-[11px] text-zinc-600">{String(i + 1).padStart(2, "0")}</p>
              <h3 className="mt-3 text-[15px] font-semibold tracking-tight">{f.t}</h3>
              <p className="mt-2 text-[13.5px] leading-relaxed text-zinc-400">{f.d}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

/* ── Trust ─────────────────────────────────────────────────────────────── */

function Trust() {
  const promises = [
    { t: "Your footage stays on your machine", d: "Processing, transcripts and renders are local. Only compact text summaries reach your agent." },
    { t: "Originals are never overwritten", d: "Source folders are read-only. Every cut is written into the project directory." },
    { t: "You approve the story and the final edit", d: "Three checkpoints: story, first cut, music. Nothing renders final without your yes." },
    { t: "Resume any unfinished project", d: "Every decision lives in a project manifest on disk. Close the laptop; continue tomorrow." },
  ];
  return (
    <section id="privacy" className="scroll-mt-16 border-t border-white/[0.06] py-24 md:py-32">
      <div className="section">
        <SectionHeading eyebrow="Trust" title="Four promises, enforced in code." center />
        <div className="mx-auto mt-14 grid max-w-5xl gap-4 sm:grid-cols-2">
          {promises.map((p) => (
            <div key={p.t} className="panel flex gap-4 p-6">
              <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-done/10 text-[13px] text-done">
                ✓
              </span>
              <div>
                <h3 className="text-[15px] font-semibold tracking-tight">{p.t}</h3>
                <p className="mt-1.5 text-[13.5px] leading-relaxed text-zinc-400">{p.d}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

/* ── Final CTA ─────────────────────────────────────────────────────────── */

function FinalCta() {
  return (
    <section className="border-t border-white/[0.06] py-24 md:py-32">
      <div className="section">
        <div className="relative overflow-hidden rounded-3xl border border-white/[0.08] bg-ink-900 px-6 py-16 text-center md:px-16">
          <div className="pointer-events-none absolute left-1/2 top-0 h-64 w-[640px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-done/[0.12] blur-[90px]" />
          <h2 className="text-gradient relative text-3xl font-semibold tracking-[-0.03em] md:text-5xl">
            Raw footage in. Finished film out.
          </h2>
          <p className="relative mx-auto mt-4 max-w-lg text-zinc-400">
            Connect once, then ask Claude: <span className="text-zinc-200">“Edit the videos in ~/Downloads/travel-day-1.”</span>
          </p>
          <div className="relative mx-auto mt-9 max-w-2xl text-left">
            <CopyCommand command={CONNECT_COMMAND} />
          </div>
          <div className="relative mt-6 flex justify-center gap-5 text-[13px]">
            <Link href="/docs" className="text-zinc-300 hover:text-white">Read the install guide →</Link>
            <a href={GITHUB_URL} className="text-zinc-500 hover:text-white">View source</a>
          </div>
        </div>
      </div>
    </section>
  );
}

/* ── Shared ────────────────────────────────────────────────────────────── */

function SectionHeading({ eyebrow, title, body, center }: { eyebrow: string; title: string; body?: string; center?: boolean }) {
  return (
    <div className={center ? "mx-auto max-w-2xl text-center" : "max-w-2xl"}>
      <p className="eyebrow text-done/90">{eyebrow}</p>
      <h2 className="text-gradient mt-4 text-3xl font-semibold leading-[1.1] tracking-[-0.03em] md:text-[42px]">{title}</h2>
      {body && <p className="mt-4 text-[16px] leading-relaxed text-zinc-400">{body}</p>}
    </div>
  );
}

function GitHubIcon() {
  return (
    <svg viewBox="0 0 16 16" className="h-4 w-4 fill-current" aria-hidden>
      <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z" />
    </svg>
  );
}
