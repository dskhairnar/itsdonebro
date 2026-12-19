export default function Home() {
  return (
    <main className="mx-auto max-w-3xl px-6 py-24">
      <p className="text-sm uppercase tracking-widest text-amber-400">
        open source · local-first · agent-first
      </p>
      <h1 className="mt-4 text-5xl font-bold">itsdonebro</h1>
      <p className="mt-4 text-xl text-zinc-400">
        From raw footage to finished video. Just get it done, bro.
      </p>
      <p className="mt-8 text-zinc-300">
        itsdonebro is not a cloud video editor — it's a local video-processing
        pipeline with an AI director on top. A Python engine on your machine
        does the heavy lifting (probe, transcribe, scene detection, quality
        checks, cutting, mixing, rendering); the agent only makes the
        decisions that need understanding, creativity, or your input.
      </p>

      <div className="mt-12 grid gap-4 sm:grid-cols-3">
        {[
          ["Scripts do the work", "FFmpeg + local whisper handle every clip — no footage or transcripts ever leave your disk."],
          ["You approve", "Three checkpoints: story, visuals, music. Then it renders."],
          ["Resumable", "Every decision lives in a project manifest on your disk."],
        ].map(([t, d]) => (
          <div key={t} className="rounded-xl border border-zinc-800 p-4">
            <h3 className="font-semibold">{t}</h3>
            <p className="mt-1 text-sm text-zinc-400">{d}</p>
          </div>
        ))}
      </div>

      <section className="mt-16">
        <h2 className="text-2xl font-semibold">Two passes, zero waste</h2>
        <div className="mt-4 space-y-4 text-zinc-300">
          <p>
            <span className="text-amber-400 font-medium">Pass 1 — fully local.</span>{" "}
            Every video is scanned, transcribed, scene-detected and quality-checked by
            scripts. The result is a compact project summary — never a 15,000-word
            transcript dump.
          </p>
          <p>
            <span className="text-amber-400 font-medium">Pass 2 — agent creative pass.</span>{" "}
            The agent reads the summary and drills into specific clips only when it
            needs to — a transcript excerpt, a contact sheet, one clip's details.
            It proposes; you approve; then it renders.
          </p>
        </div>
      </section>

      <section className="mt-16">
        <h2 className="text-2xl font-semibold">Reduce tokens, not evidence</h2>
        <ul className="mt-4 list-disc space-y-2 pl-6 text-zinc-300">
          <li>Automated results carry confidence scores — low confidence triggers deeper local analysis, never a silent guess.</li>
          <li>Quality metrics <em>flag</em> clips; they never decide a clip's story value. A dark, shaky clip can still be the best moment.</li>
          <li>Unchanged footage is never reprocessed — everything is cached by file hash.</li>
          <li>Originals are read-only, always.</li>
        </ul>
      </section>

      <pre className="mt-12 overflow-x-auto rounded-xl bg-zinc-900 p-4 text-sm">
{`git clone https://github.com/DineshKhairnar/itsdonebro
cd itsdonebro && ./scripts/setup.sh
# then ask your agent: "edit the video in ~/Downloads/day4"`}
      </pre>
    </main>
  );
}
