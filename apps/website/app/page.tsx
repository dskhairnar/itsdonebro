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
        itsdonebro is not a cloud video editor. You talk to an AI agent; the
        agent follows a video-editing skill; the skill drives a local MCP
        server; a Python engine on your machine does the cutting, mixing and
        rendering. Your footage never leaves your disk.
      </p>
      <div className="mt-12 grid gap-4 sm:grid-cols-3">
        {[
          ["Review everything", "Contact sheets + local whisper transcripts of every clip."],
          ["You approve", "Three checkpoints: story, visuals, music. Then it renders."],
          ["Resumable", "Every decision lives in a project manifest on your disk."],
        ].map(([t, d]) => (
          <div key={t} className="rounded-xl border border-zinc-800 p-4">
            <h3 className="font-semibold">{t}</h3>
            <p className="mt-1 text-sm text-zinc-400">{d}</p>
          </div>
        ))}
      </div>
      <pre className="mt-12 overflow-x-auto rounded-xl bg-zinc-900 p-4 text-sm">
{`git clone https://github.com/DineshKhairnar/itsdonebro
cd itsdonebro && ./scripts/setup.sh
# then ask your agent: "edit the video in ~/Downloads/day4"`}
      </pre>
    </main>
  );
}
