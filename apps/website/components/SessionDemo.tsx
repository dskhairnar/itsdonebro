"use client";

import { useEffect, useState } from "react";

type Line =
  | { kind: "user"; text: string }
  | { kind: "agent"; text: string; list?: string[] }
  | { kind: "tool"; name: string; result: string };

const SCRIPT: Line[] = [
  { kind: "user", text: "Edit the videos in ~/Downloads/travel-day-1" },
  { kind: "tool", name: "create_project", result: "project ready · originals read-only" },
  { kind: "tool", name: "import_media", result: "14 clips · 23.4 min · 2 duplicates skipped" },
  { kind: "tool", name: "analyze_media", result: "transcribed + reviewed locally · 0 uploads" },
  {
    kind: "agent",
    text: "I watched everything. Proposed story, 3 acts:",
    list: ["Dawn arrival at the old port", "Street food crawl, Ana's laugh", "Sunset ferry home"],
  },
  { kind: "user", text: "Love it. Keep it under 3 minutes." },
  { kind: "tool", name: "cut_clips", result: "11 selects → timeline" },
  { kind: "tool", name: "render_final", result: "travel-day-1.mp4 · 2:48 · 1080p" },
];

// Timeline clips appear as the edit progresses (index = script step that reveals them).
const CLIPS = [
  { w: 14, c: "bg-clip-violet", at: 7 },
  { w: 9, c: "bg-clip-sky", at: 7 },
  { w: 17, c: "bg-clip-amber", at: 7 },
  { w: 8, c: "bg-clip-rose", at: 7 },
  { w: 12, c: "bg-clip-violet", at: 7 },
  { w: 15, c: "bg-clip-sky", at: 7 },
  { w: 11, c: "bg-clip-amber", at: 7 },
  { w: 10, c: "bg-clip-rose", at: 7 },
];

// Delay after step N becomes visible (step 7 = rendering, matches the 2.4s playhead).
const STEP_MS = [1300, 1000, 1100, 1500, 2300, 1500, 2500, 2600];

export function SessionDemo() {
  const [step, setStep] = useState(0);
  const [reduced, setReduced] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    setReduced(mq.matches);
    if (mq.matches) {
      setStep(SCRIPT.length);
      return;
    }
    let i = 0;
    let t: ReturnType<typeof setTimeout>;
    const tick = () => {
      i = i >= SCRIPT.length + 2 ? 0 : i + 1; // two beats of rest on the finished state
      setStep(Math.min(i, SCRIPT.length));
      t = setTimeout(tick, i === 0 ? 700 : STEP_MS[i - 1] ?? 1800);
    };
    t = setTimeout(tick, 600);
    return () => clearTimeout(t);
  }, []);

  const visible = SCRIPT.slice(0, step);
  const done = step >= SCRIPT.length;
  const rendering = step === SCRIPT.length - 1 && !reduced;
  const working = step > 0 && !done;
  const stage = step <= 3 ? 0 : step <= 6 ? 1 : done ? 3 : 2;
  const status = done
    ? "Exported · travel-day-1.mp4"
    : rendering
      ? "Rendering locally…"
      : step >= 6
        ? "Cutting selects…"
        : step === 5
          ? "Waiting for your approval"
        : step >= 2
          ? "Analyzing on your machine"
          : "Ready";

  return (
    <div className="panel relative overflow-hidden" aria-label="Animated example of an itsdonebro editing session">
      {/* window chrome */}
      <div className="flex items-center justify-between border-b border-white/[0.06] px-4 py-3">
        <div className="flex items-center gap-3">
          <div className="flex gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-white/10" />
            <span className="h-2.5 w-2.5 rounded-full bg-white/10" />
            <span className="h-2.5 w-2.5 rounded-full bg-white/10" />
          </div>
          <span className="font-mono text-[11px] text-zinc-500">claude · ~/Downloads/travel-day-1</span>
        </div>
        <span className="flex items-center gap-1.5 rounded-full border border-done/25 bg-done/[0.07] px-2 py-0.5 font-mono text-[10px] uppercase tracking-wider text-done">
          <span className={`h-1.5 w-1.5 rounded-full bg-done ${working ? "animate-blink" : ""}`} />
          Local processing
        </span>
      </div>

      {/* stage rail */}
      <div className="grid grid-cols-3 border-b border-white/[0.06] font-mono text-[10px] uppercase tracking-wider">
        {["Footage", "Story", "Final cut"].map((s, i) => (
          <div
            key={s}
            className={`flex items-center gap-2 px-4 py-2 transition-colors ${
              stage > i ? "text-done" : stage === i ? "text-zinc-200" : "text-zinc-600"
            } ${i > 0 ? "border-l border-white/[0.06]" : ""}`}
          >
            <span
              className={`flex h-3.5 w-3.5 items-center justify-center rounded-full border text-[8px] ${
                stage > i ? "border-done bg-done text-ink-950" : "border-current"
              }`}
            >
              {stage > i ? "✓" : i + 1}
            </span>
            {s}
          </div>
        ))}
      </div>

      {/* conversation */}
      <div className="flex h-[300px] flex-col justify-end gap-2.5 overflow-hidden px-4 py-4 text-[13px] leading-relaxed sm:h-[290px]">
        {visible.slice(-5).map((l, i) => (
          <div key={`${step}-${i}-${visible.length}`} className="animate-fade-up">
            {l.kind === "user" && (
              <div className="flex justify-end">
                <p className="max-w-[85%] rounded-2xl rounded-br-md bg-white/[0.07] px-3.5 py-2 text-zinc-100">{l.text}</p>
              </div>
            )}
            {l.kind === "tool" && (
              <div className="flex items-center gap-2 font-mono text-[12px]">
                <span className="text-done">✓</span>
                <span className="text-zinc-300">{l.name}</span>
                <span className="truncate text-zinc-500">— {l.result}</span>
              </div>
            )}
            {l.kind === "agent" && (
              <div className="rounded-xl border border-white/[0.06] bg-ink-850 px-3.5 py-2.5">
                <p className="text-zinc-200">{l.text}</p>
                <ol className="mt-1.5 space-y-0.5 text-zinc-400">
                  {l.list?.map((x, n) => (
                    <li key={x}>
                      <span className="font-mono text-[11px] text-zinc-600">{n + 1}.</span> {x}
                    </li>
                  ))}
                </ol>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* timeline */}
      <div className="border-t border-white/[0.06] bg-ink-950/60 px-4 pb-4 pt-3">
        <div className="mb-2 flex items-center justify-between font-mono text-[10px] uppercase tracking-wider text-zinc-600">
          <span>Timeline</span>
          <span className={done ? "text-done" : ""}>
            {status}
          </span>
        </div>
        <div className="relative space-y-1.5">
          <div className="flex h-7 gap-[3px]">
            <span className="w-7 shrink-0 font-mono text-[10px] leading-7 text-zinc-600">V1</span>
            <div className="flex flex-1 gap-[3px] overflow-hidden rounded-md bg-white/[0.03]">
              {CLIPS.map((c, i) => (
                <div
                  key={i}
                  style={{ width: `${c.w}%`, transitionDelay: `${i * 70}ms` }}
                  className={`h-full rounded-[4px] ${c.c} transition-all duration-500 ${
                    step >= c.at ? "opacity-80" : "w-0 opacity-0"
                  }`}
                />
              ))}
            </div>
          </div>
          <div className="flex h-5 gap-[3px]">
            <span className="w-7 shrink-0 font-mono text-[10px] leading-5 text-zinc-600">A1</span>
            <div className="flex flex-1 items-center gap-[2px] overflow-hidden rounded-md bg-white/[0.03] px-1">
              {Array.from({ length: 64 }).map((_, i) => (
                <span
                  key={i}
                  style={{ height: `${25 + ((i * 37) % 70)}%` }}
                  className={`w-full rounded-full transition-colors duration-700 ${step >= 7 ? "bg-clip-sky/50" : "bg-white/[0.06]"}`}
                />
              ))}
            </div>
          </div>
          {(rendering || done) && (
            <div className="pointer-events-none absolute inset-y-0 left-8 right-0">
              <div
                className="absolute inset-y-[-4px] w-px bg-done shadow-[0_0_12px_2px_rgba(198,241,53,0.6)]"
                style={{ animation: rendering ? "playhead 2.4s linear forwards" : undefined, left: done ? "100%" : undefined }}
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
