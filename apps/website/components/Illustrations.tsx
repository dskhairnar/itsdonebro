/* Small product illustrations for the "How it works" steps. Pure CSS/SVG. */

export function ConnectArt() {
  return (
    <div className="relative h-full w-full p-5">
      <div className="rounded-lg border border-white/[0.07] bg-ink-950 p-3 font-mono text-[11px] leading-relaxed">
        <p className="text-zinc-500">
          <span className="text-done">$</span> claude mcp add itsdonebro …
        </p>
        <p className="text-zinc-400">✓ Added stdio MCP server itsdonebro</p>
        <p className="mt-2 text-zinc-500">
          <span className="text-done">›</span> /mcp
        </p>
        <p className="text-zinc-400">
          itsdonebro <span className="text-done">● connected</span> · 36 tools
        </p>
      </div>
      <div className="mt-3 flex items-center gap-2">
        {["clip_001.mov", "clip_002.mov", "clip_003.mp4"].map((f, i) => (
          <div key={f} className="flex-1 rounded-md border border-white/[0.06] bg-ink-850 p-1.5">
            <div
              className={`mb-1 h-8 rounded ${["bg-clip-violet/30", "bg-clip-sky/30", "bg-clip-amber/30"][i]}`}
            />
            <p className="truncate font-mono text-[9px] text-zinc-500">{f}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

export function DirectArt() {
  const cards = [
    { t: "Dawn arrival", c: "bg-clip-violet/35", ok: true },
    { t: "Street food", c: "bg-clip-amber/35", ok: true },
    { t: "Sunset ferry", c: "bg-clip-sky/35", ok: false },
  ];
  return (
    <div className="h-full w-full p-5">
      <div className="grid grid-cols-3 gap-2">
        {cards.map((c, i) => (
          <div key={c.t} className="rounded-lg border border-white/[0.07] bg-ink-850 p-1.5">
            <div className={`relative h-14 rounded-md ${c.c}`}>
              <span className="absolute left-1.5 top-1 font-mono text-[9px] text-white/70">Act {i + 1}</span>
            </div>
            <p className="mt-1.5 truncate text-[11px] text-zinc-300">{c.t}</p>
          </div>
        ))}
      </div>
      <div className="mt-3 rounded-lg border border-white/[0.07] bg-ink-950 p-2.5 text-[11px]">
        <p className="text-zinc-400">Approve this story?</p>
        <div className="mt-2 flex gap-1.5">
          <span className="rounded-md bg-done px-2 py-1 font-medium text-ink-950">Approve</span>
          <span className="rounded-md bg-white/[0.06] px-2 py-1 text-zinc-300">Swap act 2</span>
          <span className="rounded-md bg-white/[0.06] px-2 py-1 text-zinc-300">Shorter</span>
        </div>
      </div>
    </div>
  );
}

export function ExportArt() {
  return (
    <div className="h-full w-full p-5">
      <div className="rounded-lg border border-white/[0.07] bg-ink-950 p-3">
        <div className="flex items-center justify-between font-mono text-[10px] text-zinc-500">
          <span>render_final</span>
          <span className="text-done">100%</span>
        </div>
        <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-white/[0.06]">
          <div className="h-full w-full rounded-full bg-gradient-to-r from-done-dim to-done" />
        </div>
        <div className="mt-2 flex gap-[2px]">
          {[18, 10, 22, 9, 14, 16, 11].map((w, i) => (
            <div
              key={i}
              style={{ width: `${w}%` }}
              className={`h-4 rounded-[3px] ${["bg-clip-violet", "bg-clip-sky", "bg-clip-amber", "bg-clip-rose"][i % 4]} opacity-70`}
            />
          ))}
        </div>
      </div>
      <div className="mt-3 flex items-center gap-3 rounded-lg border border-done/25 bg-done/[0.05] p-2.5">
        <div className="flex h-9 w-9 items-center justify-center rounded-md bg-done/15 text-done">▶</div>
        <div className="min-w-0">
          <p className="truncate font-mono text-[11px] text-zinc-200">exports/travel-day-1.mp4</p>
          <p className="font-mono text-[10px] text-zinc-500">2:48 · 1920×1080 · validated</p>
        </div>
      </div>
    </div>
  );
}
