import type { Metadata } from "next";
import Link from "next/link";
import { Nav } from "@/components/Nav";
import { Footer } from "@/components/Footer";
import { CopyCommand } from "@/components/CopyCommand";
import { CONNECT_COMMAND, GITHUB_URL } from "@/components/site";

export const metadata: Metadata = {
  title: "Installation",
  description: "Connect itsdonebro to Claude Code with one command. Requirements, first edit, other MCP agents and troubleshooting.",
};

const toc = [
  ["requirements", "Requirements"],
  ["connect", "1 · Connect"],
  ["verify", "2 · Verify"],
  ["first-edit", "3 · Your first edit"],
  ["engine", "The local engine"],
  ["compatibility", "Compatibility"],
  ["other-agents", "Other agents"],
  ["updating", "Updating & removing"],
  ["troubleshooting", "Troubleshooting"],
  ["contributing", "Contributing"],
];

export default function Docs() {
  return (
    <>
      <Nav />
      <main className="section grid gap-12 py-16 lg:grid-cols-[200px_1fr] lg:py-20">
        <aside className="hidden lg:block">
          <nav className="sticky top-24 space-y-1 text-[13px]">
            <p className="eyebrow mb-3">On this page</p>
            {toc.map(([id, label]) => (
              <a key={id} href={`#${id}`} className="block rounded-md px-2 py-1 text-zinc-500 transition hover:bg-white/[0.04] hover:text-zinc-200">
                {label}
              </a>
            ))}
          </nav>
        </aside>

        <article className="min-w-0 max-w-3xl">
          <p className="eyebrow text-done/90">Documentation</p>
          <h1 className="text-gradient mt-4 text-4xl font-semibold tracking-[-0.03em] md:text-5xl">Install itsdonebro</h1>
          <p className="mt-4 text-[16px] leading-relaxed text-zinc-400">
            itsdonebro runs as a local MCP server that your agent launches on demand. It needs to run on your
            machine, because that's where your footage is. A hosted endpoint couldn't read your files, so there
            isn't one.
          </p>

          <H2 id="requirements">Requirements</H2>
          <div className="overflow-hidden rounded-xl border border-white/[0.07]">
            <table className="w-full text-left text-[13.5px]">
              <tbody className="divide-y divide-white/[0.06]">
                {[
                  ["Node.js 20+", "Runs the MCP server via npx", "nodejs.org"],
                  ["FFmpeg", "Probing, cutting and rendering", "brew install ffmpeg · sudo apt install ffmpeg · winget install Gyan.FFmpeg"],
                  ["Python 3.10+ or uv", "Runs the editing engine (installed for you)", "brew install python@3.12 · or install uv"],
                  ["Claude Code", "Or any MCP-compatible agent", "code.claude.com"],
                ].map(([a, b, c]) => (
                  <tr key={a} className="bg-ink-900/40">
                    <td className="whitespace-nowrap px-4 py-3 font-medium text-zinc-100">{a}</td>
                    <td className="px-4 py-3 text-zinc-400">{b}</td>
                    <td className="hidden px-4 py-3 font-mono text-[11.5px] text-zinc-500 md:table-cell">{c}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <H2 id="connect">1 · Connect to Claude Code</H2>
          <P>Run this once in any terminal. It registers itsdonebro for your user, across every project:</P>
          <CopyCommand command={CONNECT_COMMAND} />
          <P>
            Claude Code launches the server with <Code>npx</Code> when needed. There's no repository to clone
            and no JSON to edit. Prefer per-project? Drop <Code>--scope user</Code>.
          </P>

          <H2 id="verify">2 · Verify</H2>
          <P>
            Start Claude Code and run <Code>/mcp</Code>. You should see <Code>itsdonebro</Code> as{" "}
            <span className="text-done">connected</span>. To check your machine without an agent:
          </P>
          <CopyCommand command="npx -y itsdonebro doctor" size="sm" />

          <H2 id="first-edit">3 · Your first edit</H2>
          <P>Ask Claude in plain language:</P>
          <Pre>{`Edit the videos in ~/Downloads/travel-day-1`}</Pre>
          <P>
            The agent reads the bundled editing guide, creates a project next to your footage, analyzes every
            clip locally, then proposes a story. You approve three times (story, first cut, music) before
            the final render lands in the project's <Code>exports/</Code> folder.
          </P>

          <H2 id="engine">The local engine</H2>
          <P>
            On first use the server installs its Python engine into a private virtualenv at{" "}
            <Code>~/.itsdonebro/engine/&lt;version&gt;</Code>. Nothing is installed globally. The first tool
            call takes about a minute; after that it's instant. Speech-to-text (faster-whisper) is added the first
            time you transcribe, and its model downloads then too.
          </P>
          <P>To install everything up front, for example before going offline:</P>
          <CopyCommand command="npx -y itsdonebro setup --transcribe" size="sm" />
          <div className="mt-5 overflow-hidden rounded-xl border border-white/[0.07] text-[13px]">
            {[
              ["ITSDONEBRO_HOME", "Where the engine lives (default ~/.itsdonebro)"],
              ["ITSDONEBRO_ENGINE_BIN", "Use your own engine binary instead of the managed one"],
            ].map(([k, v]) => (
              <div key={k} className="flex gap-4 border-b border-white/[0.06] bg-ink-900/40 px-4 py-3 last:border-0">
                <code className="w-40 shrink-0 font-mono text-[12px] text-done">{k}</code>
                <span className="text-zinc-400">{v}</span>
              </div>
            ))}
          </div>

          <H2 id="compatibility">Compatibility</H2>
          <div className="mt-5 overflow-hidden rounded-xl border border-white/[0.07] text-[13px]">
            {[
              ["macOS", "Supported (Apple Silicon and Intel). Tested in CI."],
              ["Linux", "Supported (Debian/Ubuntu tested in CI and on a clean container). Needs python3-venv or uv."],
              ["Windows", "Experimental. CI runs on Windows but doesn't block releases yet."],
              ["Agents", "Claude Code (primary), Claude Desktop, Codex CLI, Cursor, and any MCP client that can launch a stdio server."],
              ["Runtimes", "Node.js 20+, Python 3.10+ or uv, FFmpeg with ffprobe."],
              ["GPU", "Not needed. Speech-to-text runs on the CPU (int8)."],
            ].map(([k, v]) => (
              <div key={k} className="flex gap-4 border-b border-white/[0.06] bg-ink-900/40 px-4 py-3 last:border-0">
                <span className="w-24 shrink-0 text-zinc-200">{k}</span>
                <span className="text-zinc-400">{v}</span>
              </div>
            ))}
          </div>
          <P>First-run downloads, approximately:</P>
          <ul className="space-y-2 text-[14px] leading-relaxed text-zinc-400">
            <li>Core engine (Pillow, Pydantic): about 20 MB, on the first tool call.</li>
            <li>Speech-to-text (faster-whisper and its runtime): about 200 MB, on the first transcription.</li>
            <li>Speech model: about 75 MB (tiny) to 480 MB (small, the default); larger models up to about 3 GB.</li>
          </ul>
          <P>
            If something is missing, the server still starts. <Code>doctor</Code> lists what's missing with the
            install command for your OS, and editing tools return the same fix instead of failing silently.
          </P>

          <H2 id="other-agents">Other agents</H2>
          <P>Any MCP client that can launch a stdio server works. The server is always the same command:</P>
          <Pre>{`npx -y itsdonebro`}</Pre>
          <P>Claude Desktop, Cursor and most JSON-configured clients:</P>
          <Pre>{`{
  "mcpServers": {
    "itsdonebro": { "command": "npx", "args": ["-y", "itsdonebro"] }
  }
}`}</Pre>
          <P>Codex CLI:</P>
          <Pre>{`codex mcp add itsdonebro -- npx -y itsdonebro`}</Pre>

          <H2 id="updating">Updating & removing</H2>
          <P>
            npx caches packages, so to get the newest release, run{" "}
            <Code>npx -y itsdonebro@latest doctor</Code> once, or register the server with{" "}
            <Code>itsdonebro@latest</Code> to check for updates on every launch. Each version gets its own engine
            folder, so upgrades never break an in-progress project.
          </P>
          <Pre>{`claude mcp remove itsdonebro --scope user
rm -rf ~/.itsdonebro        # managed engine + models`}</Pre>

          <H2 id="troubleshooting">Troubleshooting</H2>
          <ul className="space-y-3 text-[14px] leading-relaxed text-zinc-400">
            <li>
              <span className="text-zinc-200">Server shows “failed” in /mcp.</span> Run{" "}
              <Code>npx -y itsdonebro doctor</Code>. It prints a fix command for anything missing.
            </li>
            <li>
              <span className="text-zinc-200">First tool call is slow.</span> That's the one-time engine install.
              Watch progress in the server logs from <Code>/mcp</Code>, or pre-install with{" "}
              <Code>setup</Code>.
            </li>
            <li>
              <span className="text-zinc-200">npx: command not found.</span> Install Node.js 20+, then restart
              your terminal and Claude Code.
            </li>
            <li>
              <span className="text-zinc-200">Still stuck?</span>{" "}
              <a href={`${GITHUB_URL}/issues`} className="text-zinc-200 underline decoration-white/20 underline-offset-2 hover:decoration-done">
                Open an issue
              </a>{" "}
              with the output of <Code>doctor</Code>.
            </li>
          </ul>

          <H2 id="contributing">Contributing & development</H2>
          <P>Working on itsdonebro itself? Clone the monorepo and point your agent at your checkout:</P>
          <Pre>{`git clone ${GITHUB_URL}
cd itsdonebro && ./scripts/setup.sh
claude mcp add itsdonebro-dev \\
  -e ITSDONEBRO_ENGINE_BIN=$PWD/engine/python/.venv/bin/frameflow \\
  -- node $PWD/packages/mcp-server/dist/cli.js`}</Pre>
          <P>
            See{" "}
            <a href={`${GITHUB_URL}/blob/main/CONTRIBUTING.md`} className="text-zinc-200 underline decoration-white/20 underline-offset-2 hover:decoration-done">
              CONTRIBUTING.md
            </a>{" "}
            for the repo layout and architecture notes.
          </P>

          <div className="mt-16 flex items-center justify-between border-t border-white/[0.06] pt-6 text-[13px]">
            <Link href="/" className="text-zinc-500 hover:text-white">← Home</Link>
            <a href={GITHUB_URL} className="text-zinc-500 hover:text-white">Edit on GitHub</a>
          </div>
        </article>
      </main>
      <Footer />
    </>
  );
}

function H2({ id, children }: { id: string; children: React.ReactNode }) {
  return (
    <h2 id={id} className="mb-4 mt-14 scroll-mt-24 text-xl font-semibold tracking-tight text-zinc-100">
      <a href={`#${id}`} className="hover:text-done">{children}</a>
    </h2>
  );
}

function P({ children }: { children: React.ReactNode }) {
  return <p className="my-4 text-[14.5px] leading-relaxed text-zinc-400">{children}</p>;
}

function Code({ children }: { children: React.ReactNode }) {
  return <code className="rounded-md bg-white/[0.06] px-1.5 py-0.5 font-mono text-[12.5px] text-zinc-200">{children}</code>;
}

function Pre({ children }: { children: string }) {
  return (
    <pre className="my-4 overflow-x-auto rounded-xl border border-white/[0.07] bg-ink-950 p-4 font-mono text-[12.5px] leading-relaxed text-zinc-300">
      {children}
    </pre>
  );
}
