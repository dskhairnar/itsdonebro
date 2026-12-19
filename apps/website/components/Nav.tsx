import Link from "next/link";
import { Logo } from "./Logo";
import { GITHUB_URL } from "./site";

const links = [
  { href: "/", label: "Home" },
  { href: "/#how", label: "How it works" },
  { href: "/#features", label: "Features" },
  { href: "/docs", label: "Documentation" },
];

export function Nav() {
  return (
    <header className="sticky top-0 z-50 border-b border-white/[0.06] bg-ink-950/70 backdrop-blur-xl">
      <nav className="section flex h-14 items-center justify-between">
        <Link href="/" aria-label="itsdonebro home">
          <Logo />
        </Link>
        <div className="hidden items-center gap-7 text-[13px] text-zinc-400 md:flex">
          {links.map((l) => (
            <Link key={l.href} href={l.href} className="transition-colors hover:text-white">
              {l.label}
            </Link>
          ))}
          <a href={GITHUB_URL} className="transition-colors hover:text-white">
            GitHub
          </a>
        </div>
        <div className="flex items-center gap-2">
          <a
            href={GITHUB_URL}
            className="flex h-8 items-center rounded-lg px-3 text-[13px] text-zinc-400 transition-colors hover:text-white md:hidden"
          >
            GitHub
          </a>
          <Link
            href="/#connect"
            className="flex h-8 items-center rounded-lg bg-white px-3.5 text-[13px] font-medium text-ink-950 transition hover:bg-done"
          >
            Connect
          </Link>
        </div>
      </nav>
    </header>
  );
}
