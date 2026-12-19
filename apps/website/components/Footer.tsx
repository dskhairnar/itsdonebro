import Link from "next/link";
import { Logo } from "./Logo";
import { GITHUB_URL } from "./site";

export function Footer() {
  return (
    <footer className="border-t border-white/[0.06]">
      <div className="section flex flex-col gap-8 py-12 md:flex-row md:items-start md:justify-between">
        <div className="max-w-[260px]">
          <Logo />
          <p className="mt-3 text-[13px] leading-relaxed text-zinc-500">
            Local video engine. Open MCP interface. Agent-directed editing.
          </p>
        </div>
        <div className="grid grid-cols-2 gap-x-14 gap-y-8 text-[13px] sm:grid-cols-4">
          <div className="space-y-2">
            <p className="eyebrow mb-3">Product</p>
            <Link href="/#how" className="block text-zinc-400 hover:text-white">How it works</Link>
            <Link href="/#features" className="block text-zinc-400 hover:text-white">Features</Link>
            <Link href="/#privacy" className="block text-zinc-400 hover:text-white">Privacy</Link>
          </div>
          <div className="space-y-2">
            <p className="eyebrow mb-3">Docs</p>
            <Link href="/docs" className="block text-zinc-400 hover:text-white">Installation</Link>
            <Link href="/docs#other-agents" className="block text-zinc-400 hover:text-white">Other agents</Link>
            <Link href="/docs#troubleshooting" className="block text-zinc-400 hover:text-white">Troubleshooting</Link>
          </div>
          <div className="space-y-2">
            <p className="eyebrow mb-3">Open source</p>
            <a href={GITHUB_URL} className="block text-zinc-400 hover:text-white">GitHub</a>
            <a href={`${GITHUB_URL}/blob/main/CONTRIBUTING.md`} className="block text-zinc-400 hover:text-white">Contributing</a>
            <a href={`${GITHUB_URL}/blob/main/CODE_OF_CONDUCT.md`} className="block text-zinc-400 hover:text-white">Code of conduct</a>
            <a href={`${GITHUB_URL}/blob/main/SECURITY.md`} className="block text-zinc-400 hover:text-white">Security</a>
          </div>
          <div className="space-y-2">
            <p className="eyebrow mb-3">Legal</p>
            <a href={`${GITHUB_URL}/blob/main/LICENSE`} className="block text-zinc-400 hover:text-white">License (Apache-2.0)</a>
            <a href={`${GITHUB_URL}/blob/main/PRIVACY.md`} className="block text-zinc-400 hover:text-white">Privacy</a>
            <a href={`${GITHUB_URL}/blob/main/USAGE_POLICY.md`} className="block text-zinc-400 hover:text-white">Terms of use</a>
            <a href={`${GITHUB_URL}/blob/main/TRADEMARKS.md`} className="block text-zinc-400 hover:text-white">Trademarks</a>
          </div>
        </div>
      </div>
      <div className="section border-t border-white/[0.04] py-5 font-mono text-[11px] text-zinc-600">
        © {new Date().getFullYear()} itsdonebro contributors · Code under Apache-2.0, docs under CC BY 4.0 · No cookies, no analytics.
      </div>
    </footer>
  );
}
